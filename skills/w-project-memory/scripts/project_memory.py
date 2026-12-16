#!/usr/bin/env python3
"""Preview, initialize or check a project's Markdown memory. Python 3.9+, POSIX."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

STARTER = Path(__file__).resolve().parents[1] / "starter"
FILES = ("README.md", "AGENTS.md", "docs/project.md", "tasks/todo.md")
AGE = ("docs/context/project-context.md", "docs/context/ai-autonomy-policy.md",
       "docs/index.md", "docs/roadmaps", "docs/plans")
ALLOWED = {".git", "LICENSE", "README.md"}
LINK = re.compile(r'!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+"[^"]*")?\s*\)')


class Blocked(Exception):
    """Unsafe target or invalid preview."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def target_root(raw):
    if not raw.strip():
        raise Blocked("请指定已有的项目目录")
    path = Path(raw).expanduser().absolute()
    for parent in (*reversed(path.parents), path):
        # macOS exposes its system temporary directories through these aliases.
        if parent.is_symlink() and not (
            sys.platform == "darwin" and str(parent) in ("/tmp", "/var")
            and str(parent.resolve()) == "/private" + str(parent)
        ):
            raise Blocked(f"目标路径包含符号链接 {parent}")
    root = path.resolve(strict=True)
    if not root.is_dir() or root == root.parent:
        raise Blocked("目标必须为已有项目目录，不能是文件系统根目录")
    return root


def inspect(root):
    """Inspect only known paths. Never descend into linked project directories."""
    for name in ("docs", "tasks", "docs/context"):
        path = root / name
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise Blocked(f"目录冲突 {name}")
    docs = {}
    for name in FILES:
        path = root / name
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise Blocked(f"文件冲突 {name}")
        if path.exists():
            docs[name] = path.read_bytes()
    signals = [name for name in AGE if (root / name).is_symlink() or (root / name).exists()]
    if re.search(rb'\bAGE\b|(?i:attractor-guided|docs/(?:context/|roadmaps/|plans/))',
                 docs.get("AGENTS.md", b"")):
        signals.append("AGENTS.md")
    entries = sorted(p.name for p in root.iterdir())
    if signals:
        reason = "可能使用 AGE 或已有文档体系，沿用原入口并核对职责 " + ", ".join(signals)
    elif len(docs) == len(FILES):
        reason = ""
    elif set(entries) - ALLOWED:
        reason = "已有项目，先映射文档职责，不自动补缺。其他入口 " + repr(
            sorted(set(entries) - ALLOWED)[:8])
    else:
        reason = ""
        for name in entries:
            path = root / name
            if path.is_symlink() or not (path.is_file() or (name == ".git" and path.is_dir())):
                raise Blocked(f"入口类型异常 {name}")
    return docs, entries, reason


def identity(path):
    info = path.stat()
    return info.st_dev, info.st_ino


def plan(root):
    docs, entries, reason = inspect(root)
    if reason or len(docs) == len(FILES):
        return docs, reason, {}, ""
    templates = {name: (STARTER / name).read_bytes() for name in FILES}
    inputs = [str(root), identity(root), entries,
              {k: digest(v) for k, v in docs.items()},
              {k: digest(v) for k, v in templates.items()}]
    token = digest(json.dumps(inputs, sort_keys=True).encode())
    return docs, "", {k: v for k, v in templates.items() if k not in docs}, token


def create(root, token, pending):
    """Bind writes to the previewed directory and newly created subdirectories."""
    directory = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(root, directory)
    created = []
    try:
        info = os.fstat(fd)
        if (info.st_dev, info.st_ino) != identity(root) or plan(root)[3] != token:
            raise Blocked("现场变化，请重新预览")
        for name, data in pending.items():
            path = Path(name)
            parent = fd
            if path.parent != Path("."):
                os.mkdir(str(path.parent), dir_fd=fd)
                created.append(str(path.parent) + "/")
                parent = os.open(str(path.parent), directory, dir_fd=fd)
            try:
                flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW
                out = os.open(path.name, flags, 0o644, dir_fd=parent)
                created.append(name)
                with os.fdopen(out, "wb") as stream:
                    stream.write(data)
            finally:
                if parent != fd:
                    os.close(parent)
    except OSError:
        print("已创建（可能未写完）", created, "未创建", sorted(set(pending) - set(created)))
        raise
    finally:
        os.close(fd)


def initialize(root, approval):
    docs, reason, pending, token = plan(root)
    for name in docs:
        print("KEEP", name)
    if reason:
        print("REVIEW", reason)
    for name in pending:
        print("CREATE", name)
    if approval is not None:
        if not token or approval != token:
            if token:
                print("当前预览 --apply", token)
            raise Blocked("摘要不匹配或本次无可执行计划，请重新预览")
        create(root, token, pending)
        print("已创建", len(pending), "份文件。请填写真实内容并运行 check。")
    elif token:
        print("预览，未写入。应用参数 --apply", token)
    elif not reason:
        print("四个标准路径已存在，未写入。请用 check 核对结构。")
    return int(bool(reason))


def prose(text):
    fence = ""
    for num, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
                fence = ""
            continue
        begin = re.match(r' {0,3}(`{3,}|~{3,})', line)
        if begin:
            fence = begin[1]
            continue
        yield num, re.sub(r'`[^`]*`', '', line)


def link_issue(root, source, href):
    try:
        url = urlsplit(href)
        if url.scheme or url.netloc or not url.path:
            return None
        dest = ((root / source).parent / unquote(url.path)).resolve()
        if not dest.is_relative_to(root):
            return "越界引用"
        if not dest.exists():
            return "缺失引用"
    except (OSError, ValueError, RuntimeError):
        return "无效路径"
    return None


def check(root):
    docs, _, reason = inspect(root)
    if reason:
        print("REVIEW", reason, "仅列出已识别入口，未验证完整性。")
        for name in docs:
            print("KEEP", name)
        if "AGENTS.md" in docs and len(docs) < len(FILES):
            print("待核对职责（允许使用其他路径）", sorted(set(FILES) - docs.keys()))
        return 1
    issues = 0
    for name in FILES:
        if name not in docs:
            print("缺少文件", name)
            issues += 1
            continue
        text = docs[name].decode("utf-8")
        if not text.strip():
            print("空文件", name)
            issues += 1
        for num, line in prose(text):
            if "待填写" in line:
                print(f"{name}:{num} 残留占位符")
                issues += 1
            for match in LINK.finditer(line):
                href = match[1] or match[2]
                issue = link_issue(root, name, href)
                if issue:
                    print(f"{name}:{num} {issue} {href!r}")
                    issues += 1
    print(f"四文件结构检查发现 {issues} 处问题。未验证业务行为、命令或验收结论。")
    return int(bool(issues))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    init = subs.add_parser("init", help="默认只预览", allow_abbrev=False)
    init.add_argument("target")
    init.add_argument("--apply", metavar="SHA256", help="应用当前预览摘要")
    subs.add_parser("check", help="只读检查").add_argument("target")
    args = parser.parse_args(argv)
    try:
        root = target_root(args.target)
        print("目标", root)
        if args.action == "check":
            return check(root)
        if os.name != "posix":
            raise Blocked("初始化需要 POSIX 系统")
        return initialize(root, args.apply)
    except (Blocked, OSError, ValueError, RuntimeError) as error:
        print("BLOCK", error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
