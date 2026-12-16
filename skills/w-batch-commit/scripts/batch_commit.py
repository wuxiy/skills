#!/usr/bin/env python3
"""List changes or commit an ordered JSON plan from stdin. Run at the repo root."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args, data=None):
    result = subprocess.run(
        ["git", "--no-optional-locks", "--literal-pathspecs", *args],
        input=data, stdout=subprocess.PIPE, check=True,
    )
    return os.fsdecode(result.stdout).rstrip("\n")


def current():
    ref = git("symbolic-ref", "HEAD")
    require(ref.startswith("refs/heads/"), "需要本地分支")
    return ref.removeprefix("refs/heads/"), git("rev-parse", "--verify", "HEAD")


def signature(path):
    try:
        s = os.lstat(path)
    except FileNotFoundError:
        return None
    return s.st_mode, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def snapshot():
    branch, head = current()
    records = git("status", "--porcelain=v1", "--no-renames", "-zuall").split("\0")[:-1]
    changes = [(r[:2], r[3:], signature(r[3:])) for r in records]
    key = json.dumps([os.getcwd(), branch, head, changes]).encode()
    return branch, head, changes, hashlib.sha256(key).hexdigest()[:16]


def parse_plan(changes):
    rows = json.load(sys.stdin)
    require(isinstance(rows, list) and rows, "需要非空批次列表")
    plan, seen = [], set()
    for row in rows:
        require(isinstance(row, list) and len(row) >= 2, "每批需要消息和文件编号")
        message, *numbers = row
        require(isinstance(message, str) and message.strip() and "\0" not in message,
                "提交消息无效")
        batch = []
        for number in numbers:
            require(type(number) is int and 1 <= number <= len(changes), "文件编号无效")
            code, path, info = changes[number - 1]
            require(path not in seen, f"重复路径 {path!r}")
            require(code in {"??", " A", " M", " D", " T", "A ", "M ", "D ", "T "},
                    f"部分暂存或状态异常 {path!r}")
            if info:
                require(stat.S_ISREG(info[0]) or stat.S_ISLNK(info[0]),
                        f"不支持目录、子模块或特殊文件 {path!r}")
            seen.add(path)
            batch.append((code, path, info))
        plan.append((message, batch))
    return plan


def check_repo():
    require(not os.environ.get("GIT_INDEX_FILE"), "请使用项目默认索引")
    require(git("rev-parse", "--show-toplevel") == os.getcwd(), "请在仓库根目录运行")
    git_dir = Path(git("rev-parse", "--absolute-git-dir"))
    for marker in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge",
                   "rebase-apply", "sequencer", "BISECT_START"):
        require(not (git_dir / marker).exists(),
                f"存在进行中的 Git 操作 {marker}")
    require(not git("ls-files", "-u"), "存在未解决冲突")


def remote_head(remote, ref):
    lines = git("ls-remote", "--refs", remote, ref).splitlines()
    return next((line.split("\t")[0] for line in lines if line.endswith("\t" + ref)), None)


def check_remote(args, ref, head):
    remote = args.push
    require(remote in git("remote").splitlines() and not remote.startswith("-"),
            "请指定已配置的远端名")
    url = git("remote", "get-url", "--push", "--all", remote)
    require("\n" not in url and url == git("remote", "get-url", remote),
            "需要唯一且可回读的同一推送地址")
    tip = remote_head(remote, ref)
    if tip is None:
        require(args.new_branch, "远端无同名分支，核对发布范围后使用 --new-branch")
    elif tip != head:
        require(args.include_ahead, "远端与本地起点不同，请核对已有提交或分叉")
        git("merge-base", "--is-ancestor", tip, head)
    return tip


def commit_batch(branch, parent, message, batch):
    live_branch, live_head, changes, _ = snapshot()
    require((live_branch, live_head) == (branch, parent), "分支或 HEAD 已改变")
    paths = [path for _, path, _ in batch]
    selected = set(paths)
    # The previous batch's hooks may have changed the index or later files.
    actual = [entry for entry in changes if entry[1] in selected]
    require(sorted(actual) == sorted(batch), "待提交文件或暂存状态已改变")
    # --only keeps unrelated staged work out. New paths must first be known to Git.
    new = [path for code, path, _ in batch if code == "??"]
    if new:
        git("add", "--intent-to-add", "--", *new)
    git("commit", "--only", "-q", "-F", "-", "--", *paths, data=message.encode("utf-8"))
    actual_branch, head = current()
    print(head[:12], git("log", "-1", "--format=%s", head), flush=True)
    require(actual_branch == branch and git("show", "-s", "--format=%P", head) == parent,
            "提交后分支或父提交异常")
    changed = git("diff", "--name-only", "--no-renames", "-z", parent, head).split("\0")[:-1]
    require(set(changed) == set(paths), "实际提交路径与计划不符")
    require(not git("status", "--porcelain", "-z", "--", *paths), "提交后文件仍有变动")
    return head


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", metavar="SNAPSHOT", help="commit [[message, id, ...], ...]")
    parser.add_argument("--push", metavar="REMOTE", help="push once to the same branch name")
    parser.add_argument("--include-ahead", action="store_true", help="include reviewed local commits")
    parser.add_argument("--new-branch", action="store_true", help="allow creating the remote branch")
    args = parser.parse_args()
    require(args.apply or not args.push, "--push 需要 --apply")
    require(args.push or not (args.include_ahead or args.new_branch), "缺少 --push")
    check_repo()
    branch, head, changes, key = snapshot()
    if not args.apply:
        print(branch, head[:12], "snapshot", key)
        for number, (code, path, _) in enumerate(changes, 1):
            print(number, code, json.dumps(path, ensure_ascii=False))
        return

    require(key == args.apply, "快照已改变，请重新列出变更")
    plan = parse_plan(changes)
    selected = {path for _, batch in plan for _, path, _ in batch}
    require(sum(path in selected for _, path, _ in changes) == len(selected),
            "同一路径有多条状态，检查暂存删除后重建的文件")
    ref = "refs/heads/" + branch
    if args.push:
        tip = check_remote(args, ref, head)
    for message, batch in plan:
        head = commit_batch(branch, head, message, batch)
    remaining = snapshot()[2]
    print(f"完成 {len(plan)} 批，剩余 {len(remaining)} 项", flush=True)
    if args.push:
        require(not any(path in selected for _, path, _ in remaining), "已提交文件再次变化")
        require(current() == (branch, head), "推送前分支或 HEAD 已改变")
        require(remote_head(args.push, ref) == tip, "远端在提交期间已改变")
        git("push", "--quiet", "--no-follow-tags", "--recurse-submodules=no",
            args.push, f"{head}:{ref}")
        require(remote_head(args.push, ref) == head, "推送后远端回读不一致")
        print(f"已核对 {args.push}/{branch} {head}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"停止，保留现场。{error}")
