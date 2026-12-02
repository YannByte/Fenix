#!/usr/bin/env python3
"""比较基线与工作区或指定提交中的指令，列出未找到原文的行。

按空白归一化比较，忽略标题和纯标记。结果供人工核对，不能证明改写保留了语义。
退出码：0 无缺失，1 有缺失，2 参数、Git 或读取失败。
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

INSTRUCTION_GLOBS = (
    "AGENTS.md",
    "*/AGENTS.md",
    "CLAUDE.md",
    "*/CLAUDE.md",
    "GEMINI.md",
    ".claude/rules/*.md",
    ".claude/skills/*.md",
    ".agents/*.md",
    ".cursor/rules/*",
    ".github/copilot-instructions.md",
    ".github/instructions/*.md",
    "skills/*.md",
)
MAX_FILE_BYTES = 2_000_000
MAX_REPORTED = 200
# 将标题与纯标记排除在逐行比较之外。
MARKUP_ONLY = re.compile(r"^(?:#.*|---+|[|:\-\s]+|```\w*|[-*]|\d+\.)$")


def is_instruction(path: str, extra: list[str]) -> bool:
    # fnmatch's `*` crosses `/`, so `*/AGENTS.md` covers nested guides at any depth.
    return any(fnmatch.fnmatch(path, pattern) for pattern in (*INSTRUCTION_GLOBS, *extra))


def normalize(line: str) -> str:
    return " ".join(line.split())


def countable(text: str) -> bool:
    return len(text) >= 3 and not MARKUP_ONLY.match(text)


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, check=False, timeout=15
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git {' '.join(args[:2])} failed: {detail}")
    return result.stdout


def tree_files(root: Path, base: str, extra: list[str]) -> dict[str, list[str]]:
    revision = git(root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").decode().strip()
    entries = git(root, "ls-tree", "-r", "-z", revision).split(b"\0")
    files: dict[str, list[str]] = {}
    for entry in filter(None, entries):
        metadata, raw = entry.split(b"\t", 1)
        mode, _, blob = metadata.split()
        name = raw.decode("utf-8", errors="surrogateescape")
        if mode in (b"100644", b"100755") and is_instruction(name, extra):
            object_name = blob.decode("ascii")
            if int(git(root, "cat-file", "-s", object_name)) > MAX_FILE_BYTES:
                raise RuntimeError(f"指令文件超出读取上限：{name!r}")
            content = git(root, "cat-file", "blob", object_name)
            files[name] = content.decode("utf-8").splitlines()
    return files


def current_files(root: Path, extra: list[str]) -> dict[str, list[str]]:
    names = git(
        root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"
    ).split(b"\0")
    files: dict[str, list[str]] = {}
    resolved_root = root.resolve()
    for raw in names:
        name = raw.decode("utf-8", errors="surrogateescape")
        if not name or not is_instruction(name, extra):
            continue
        path = root / name
        if path.is_symlink() or not path.is_file():
            continue
        if resolved_root not in path.resolve().parents:
            continue
        with path.open("rb") as handle:
            content = handle.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES:
            raise RuntimeError(f"指令文件超出读取上限：{name!r}")
        files[name] = content.decode("utf-8").splitlines()
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", help="精简前的 Git 版本，例如 HEAD 或提交号")
    parser.add_argument("root", nargs="?", default=".", help="仓库根目录，默认使用当前目录")
    parser.add_argument(
        "--head",
        metavar="REV",
        help="对照指定提交中的文件",
    )
    parser.add_argument(
        "--include",
        action="append",
        default=[],
        metavar="GLOB",
        help="额外的指令文件匹配模式，例如 docs/agent/*.md，可以重复指定",
    )
    args = parser.parse_args()
    root = Path(args.root)
    if shutil.which("git") is None:
        print("moved_lines_status: ERROR\nmoved_lines_error: git not found", file=sys.stderr)
        return 2
    try:
        before = tree_files(root, args.base, args.include)
        after = tree_files(root, args.head, args.include) if args.head else current_files(root, args.include)
    except (RuntimeError, OSError, UnicodeError, subprocess.TimeoutExpired) as error:
        print(f"moved_lines_status: ERROR\nmoved_lines_error: {error}", file=sys.stderr)
        return 2

    remaining = Counter(
        text for lines in after.values() for text in map(normalize, lines) if countable(text)
    )
    missing: list[tuple[str, int, str]] = []
    base_count = 0
    for name in sorted(before):
        for number, line in enumerate(before[name], 1):
            text = normalize(line)
            if not countable(text):
                continue
            base_count += 1
            if remaining[text] > 0:
                remaining[text] -= 1
            else:
                missing.append((name, number, text))

    print("=== MOVED LINES ===")
    print(f"moved_lines_status: {'WARN' if missing else 'PASS'}")
    print(f"moved_lines_base: {args.base}")
    print(f"moved_lines_head: {args.head or 'working tree'}")
    print(f"moved_lines_base_files: {len(before)}")
    print(f"moved_lines_current_files: {len(after)}")
    print(f"moved_lines_base_lines: {base_count}")
    print(f"moved_lines_missing: {len(missing)}")
    if missing:
        print("missing_lines（逐项确认改写或删除是否保留原意）：")
        for name, number, _ in missing[:MAX_REPORTED]:
            print(f"  {name!r}:{number}")
        if len(missing) > MAX_REPORTED:
            print(f"  ... {len(missing) - MAX_REPORTED} more")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
