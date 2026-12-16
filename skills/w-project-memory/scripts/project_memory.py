#!/usr/bin/env python3
"""Initialize, check or follow a project's Markdown memory. Python 3.9+, POSIX."""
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
HANDOFF = ("AGENTS.md", "tasks/todo.md", "docs/project.md")
AGE = ("docs/context/project-context.md", "docs/context/ai-autonomy-policy.md",
       "docs/index.md", "docs/roadmaps", "docs/plans")
ALLOWED = {".git", "LICENSE", "README.md"}
LINK = re.compile(r'!?\[[^\]]*\]\(\s*(?:<([^>]+)>|((?:[^\s()]|\([^\s()]*\))+))(?:\s+"[^"]*")?\s*\)')
INLINE_CODE = re.compile(r'(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)')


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
    comment = False
    for num, line in enumerate(text.splitlines(), 1):
        line = re.sub(r'^(?: {0,3}> ?)+', '', line)
        if fence:
            if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
                fence = ""
            continue
        begin = re.match(r' {0,3}(`{3,}|~{3,})', line)
        if begin and not comment:
            fence = begin[1]
            continue
        line = INLINE_CODE.sub(" ", line)
        if comment:
            _, end, line = line.partition("-->")
            if not end:
                continue
            comment = False
        line = re.sub(r"<!--.*?-->", " ", line)
        if "<!--" in line:
            line = line.partition("<!--")[0]
            comment = True
        yield num, line


def local_path(href):
    url = urlsplit(href)
    if url.scheme or url.netloc or not url.path:
        return None
    return unquote(url.path)


def link_issue(root, source, href):
    try:
        path = local_path(href)
        if path is None:
            return None
        dest = ((root / source).parent / path).resolve()
        if not dest.is_relative_to(root):
            return "越界引用"
        if not dest.exists():
            return "缺失引用"
    except (OSError, ValueError, RuntimeError):
        return "无效路径"
    return None


def route_file(root, name):
    path = Path(name)
    if path.is_absolute() or ".." in path.parts or not name.lower().endswith(".md"):
        raise Blocked(f"请用项目根目录下的相对 Markdown 路径 {name!r}")
    current = root
    for part in path.parts:
        current /= part
        if current.is_symlink():
            raise Blocked(f"路径含符号链接 {name!r}")
    return path


def points_to(root, source, line, target):
    for match in LINK.finditer(line):
        if match[0].startswith("!"):
            continue
        try:
            href = local_path(match[1] or match[2])
            if not href or href.endswith(("/", "/.")):
                continue
            path = source.parent / href
            # Do not follow unrelated links or accept an absolute machine path.
            if path.is_absolute() or Path(os.path.normpath(path)) != target:
                continue
            # An explicit link to a missing file is still an edge. The next step
            # reports the missing file separately from a removed navigation link.
            if not (root / target).exists() or (root / path).resolve(strict=True) == root / target:
                return True
        except (OSError, ValueError, RuntimeError):
            continue
    return False


def walk(root, names):
    """Check one explicit chain. Never crawl a project or execute its content."""
    if len(names) < 2:
        raise Blocked("自定义路线至少指定两个文件")
    route = [route_file(root, name) for name in names]
    for i, source in enumerate(route):
        path = root / source
        if not path.is_file():
            print("缺少文件", source)
            return 1
        text = path.read_text(encoding="utf-8-sig")
        if not text.strip():
            print("空文件", source)
            return 1
        target = route[i + 1] if i + 1 < len(route) else None
        edge = None
        for num, line in prose(text):
            if "待填写" in line:
                print(f"{source}:{num} 残留占位符")
                return 1
            if target and not edge and points_to(root, source, line, target):
                edge = num
        if target:
            if not edge:
                print(f"缺少可用链接 {source} → {target}")
                return 1
            print(f"{source}:{edge} → {target}")
    print("指定路线可达。未验证锚点、规则、证据时效或验收结论。")
    return 0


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
    walk_cmd = subs.add_parser("walk", help="只读核对指定交接路线")
    walk_cmd.add_argument("target")
    walk_cmd.add_argument("files", nargs="*", help="依次给出相对路径，默认 AGENTS → 任务 → 项目约定")
    args = parser.parse_args(argv)
    try:
        root = target_root(args.target)
        print("目标", root)
        if args.action == "check":
            return check(root)
        if args.action == "walk":
            return walk(root, args.files or HANDOFF)
        if os.name != "posix":
            raise Blocked("初始化需要 POSIX 系统")
        return initialize(root, args.apply)
    except (Blocked, OSError, ValueError, RuntimeError) as error:
        print("BLOCK", error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
