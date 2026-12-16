"""Integration tests use only disposable worktrees and a local bare remote."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "batch_commit.py"


class BatchCommitTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q", "-b", "main", "work")
        self.git("init", "--bare", "-q", "-b", "main", "remote")
        self.root /= "work"
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")
        self.git("remote", "add", "origin", "../remote")
        for name in ("code", "notes", "other"):
            self.write(name, "old")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.git("push", "-qu", "origin", "main")
        self.base = self.git("rev-parse", "HEAD")
        self.write("code")
        self.write("notes")

    def write(self, name, content="new"):
        path = self.root / name
        path.write_text(content, encoding="utf-8")
        return path

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env,
                                       text=True).rstrip()

    def run_script(self, *args, plan=None, fail=False):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                                env=self.env, text=True, input=json.dumps(plan),
                                capture_output=True)
        self.assertEqual(result.returncode, int(fail), result.stdout + result.stderr)
        return result.stdout

    def preview(self):
        lines = self.run_script().splitlines()
        self.ids = {json.loads(line[line.index('"'):]): int(line.split()[0])
                    for line in lines[1:]}
        return lines[0].split()[-1]

    def remote(self):
        return self.git("ls-remote", "origin", "refs/heads/main").split()[0]

    def test_batches_once_literal_names_and_unrelated_index(self):
        self.write("other", "keep staged")
        self.git("add", "other")
        self.write("other", "keep unstaged")
        odd = ":(glob)* 中文\n.txt"
        self.write(odd)
        (self.root / "notes").unlink()
        self.git("rm", "notes")
        before = self.git("status", "--porcelain")
        hook = self.write("../remote/hooks/post-receive", "#!/bin/sh\necho push >>calls\n")
        hook.chmod(0o755)
        key = self.preview()
        self.assertEqual(before, self.git("status", "--porcelain"))
        msg = "调整代码\n\nwhy: 示例 $(touch unexpected)"
        plan = [[msg, self.ids["code"], self.ids[odd]], ["删除笔记", self.ids["notes"]]]
        self.run_script("--apply", key, "--push", "origin", plan=plan)
        self.assertEqual(self.git("rev-parse", "HEAD~2"), self.base)
        self.assertEqual(self.git("log", "-1", "--format=%B", "HEAD^"), msg)
        self.assertFalse((self.root / "unexpected").exists())
        self.assertEqual(self.git("show", "HEAD^:" + odd), "new")
        self.assertNotIn("notes", self.git("ls-tree", "--name-only", "HEAD"))
        self.assertEqual(self.git("status", "--porcelain"), "MM other")
        self.assertEqual(self.git("show", ":other"), "keep staged")
        self.assertEqual(self.git("show", "HEAD:other"), "old")
        self.assertEqual(self.remote(), self.git("rev-parse", "HEAD"))
        self.run_script("--apply", key, "--push", "origin", plan=plan, fail=True)
        self.assertEqual((self.root / "../remote/calls").read_text(), "push\n")

    def test_invalid_later_batch_and_partial_staging(self):
        self.git("add", "notes")
        self.write("notes", "later")
        key = self.preview()
        index = self.git("write-tree")
        for row in [["partial", 2], ["duplicate", 1], ["unknown", 3], [" ", 2], ["bad", True]]:
            self.run_script("--apply", key, plan=[["first", 1], row], fail=True)
            self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
            self.assertEqual(self.git("write-tree"), index)

    def test_staged_deletion_replaced_on_disk(self):
        self.git("rm", "--cached", "notes")
        key = self.preview()
        self.run_script("--apply", key, plan=[["edit", 1], ["ambiguous", 2]], fail=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertTrue((self.root / "notes").exists())

    def test_rejected_push_keeps_local_commits(self):
        hook = self.write("../remote/hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.run_script("--apply", self.preview(), "--push", "origin",
                        plan=[["edit", 1], ["docs", 2]], fail=True)
        self.assertEqual(self.git("rev-parse", "HEAD~2"), self.base)
        self.assertEqual(self.remote(), self.base)

    def test_changed_snapshot_and_local_only(self):
        key = self.preview()
        self.write("code", "changed")
        self.run_script("--apply", key, plan=[["edit", 1]], fail=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.run_script("--apply", self.preview(), plan=[["edit", 1]])
        self.assertEqual(self.remote(), self.base)
        self.assertEqual(self.git("show", "HEAD:code"), "changed")

    def test_hook_stops_before_push(self):
        hook = self.write(".git/hooks/commit-msg", '#!/bin/sh\n! grep -q blocked "$1"\n')
        hook.chmod(0o755)
        self.run_script("--apply", self.preview(), "--push", "origin",
                        plan=[["allowed", 1], ["blocked", 2]], fail=True)
        self.assertEqual(self.remote(), self.base)
        self.assertEqual(self.git("log", "-1", "--format=%s"), "allowed")
        self.assertEqual(self.git("diff", "--name-only"), "notes")

    def test_ahead_needs_explicit_scope(self):
        self.git("commit", "-qm", "prior", "--", "code")
        key = self.preview()
        args = ["--apply", key, "--push", "origin"]
        self.run_script(*args, plan=[["docs", 1]], fail=True)
        self.assertEqual(self.remote(), self.base)
        self.run_script(*args, "--include-ahead", plan=[["docs", 1]])
        self.assertEqual(self.remote(), self.git("rev-parse", "HEAD"))

    def test_diverged_remote(self):
        tip = self.git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "other")
        self.git("push", "-q", "origin", tip + ":refs/heads/main")
        self.run_script("--apply", self.preview(), "--push", "origin", "--include-ahead",
                        plan=[["edit", 1]], fail=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.remote(), tip)

    def test_new_remote_branch_opt_in(self):
        self.git("switch", "-qc", "topic")
        args = ["--apply", self.preview(), "--push", "origin"]
        self.run_script(*args, plan=[["edit", 1]], fail=True)
        self.run_script(*args, "--new-branch", plan=[["edit", 1]])
        self.assertEqual(self.remote(), self.base)
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/topic").split()[0],
                         self.git("rev-parse", "HEAD"))


if __name__ == "__main__":
    unittest.main()
