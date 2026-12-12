from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = ROOT / "guildmas-report.md"
IGNORED_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache"}
CODE_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs", ".c", ".h", ".cpp", ".cs", ".rb", ".php", ".sh"}
MARKERS = ("TO" + "DO", "FIX" + "ME", "X" + "XX")
TODO_PATTERN = re.compile(r"\b(" + "|".join(MARKERS) + r")\b", re.IGNORECASE)


def scan_repository() -> tuple[list[str], list[tuple[str, int, str]]]:
    code_files: list[str] = []
    todos: list[tuple[str, int, str]] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or any(part in IGNORED_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix.lower() not in CODE_SUFFIXES:
            continue
        relative = path.relative_to(ROOT).as_posix()
        code_files.append(relative)
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError):
            continue
        for line_number, line in enumerate(lines, 1):
            if TODO_PATTERN.search(line):
                todos.append((relative, line_number, line.strip()))
    return code_files, todos


def build_report() -> str:
    code_files, todos = scan_repository()
    result = "NICE" if not todos else "NAUGHTY"
    lines = [
        "# 🎄 Guildmas Naughty-or-Nice Report",
        "",
        f"## The verdict: {result}",
        "",
        "A festive scan of repository source files and tracked markers.",
        "",
        f"- Source files scanned: **{len(code_files)}**",
        f"- Markers found: **{len(todos)}**",
        "",
        "## Source files",
    ]
    lines.extend(f"- `{name}`" for name in code_files)
    if not code_files:
        lines.append("- No source files found.")
    lines.extend(["", "## Naughty list"])
    if todos:
        lines.extend(f"- `{name}:{number}` — {text}" for name, number, text in todos)
    else:
        lines.append("- No tracked markers found. Santa approves! 🎅")
    lines.extend(["", "_Happy Guildmas! May your builds be merry and your bugs be few._", ""])
    return "\n".join(lines)


def post_issue_comment(report: str, token: str) -> str:
    request = Request(
        "https://api.github.com/repos/f2d42/warp/issues/1/comments",
        data=json.dumps({"body": report}).encode("utf-8"),
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "guildmas-naughty-or-nice",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError) as error:
        status = getattr(error, "code", "network error")
        raise RuntimeError(f"GitHub comment request failed ({status}).") from None
    comment_url = payload.get("html_url")
    if not isinstance(comment_url, str):
        raise RuntimeError("GitHub response did not contain a comment html_url.")
    return comment_url


def main() -> int:
    report = build_report()
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Report saved to {REPORT_PATH}")

    token = os.environ.get("GH_TOKEN")
    if not token:
        print("GH_TOKEN is not set; report was generated but no Issue comment was posted.", file=sys.stderr)
        return 1
    try:
        print(post_issue_comment(report, token))
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
