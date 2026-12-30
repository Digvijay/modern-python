"""Offline checks: links between files, lesson structure and forbidden characters.

Usage: python3 scripts/check_repo.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = {".md", ".py", ".cs", ".csproj", ".sh", ".yml", ".json", ".toml", ".lock"}
SKIP = {".git", "bin", "obj", "artifacts", ".venv", "__pycache__", "node_modules"}
SECTIONS = ["In plain words", "Words you will meet", "The problem", "Common mistakes", "The first draft", "Break it, then fix it",
            "The story so far", "Trade-offs", "Check yourself", "Key points"]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
problems = []

for path in sorted(ROOT.rglob("*")):
    if any(p in SKIP or p.startswith(".scratch") for p in path.relative_to(ROOT).parts):
        continue
    if not path.is_file() or path.suffix not in TEXT:
        continue
    name = path.relative_to(ROOT).as_posix()
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    if re.search("[\u2013\u2014]", text):
        problems.append(f"{name}: contains an en or em dash")
    if path.suffix == ".sh" and b"\r\n" in raw:
        problems.append(f"{name}: has Windows line endings, which break in bash")
    if path.suffix == ".md":
        prose = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)
        for target in LINK.findall(prose):
            if not re.match(r"[a-z]+:|#", target) and not (path.parent / target.split("#")[0]).exists():
                problems.append(f"{name}: broken link {target}")

PUBLIC = {"pypi.org", "files.pythonhosted.org"}
hosts = set(re.findall(r'https?://([^/"]+)', (ROOT / "uv.lock").read_text(encoding="utf-8")))
if hosts - PUBLIC:
    problems.append(f"uv.lock: packages must come from PyPI, found {', '.join(sorted(hosts - PUBLIC))}")

for lesson in sorted(p for p in (ROOT / "lessons").iterdir() if p.is_dir()):
    for required in ("README.md", "verify.sh"):
        if not (lesson / required).exists():
            problems.append(f"lessons/{lesson.name}: missing {required}")
    readme = lesson / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        for section in SECTIONS:
            if not re.search(rf"^## {re.escape(section)}", text, re.M):
                problems.append(f"lessons/{lesson.name}: no section '{section}'")
        if text.count("<details>") < 6:
            problems.append(f"lessons/{lesson.name}: needs collapsed answers, a hint and a solution")
        if "```mermaid" in text:
            problems.append(f"lessons/{lesson.name}: uses Mermaid")

print("\n".join(problems) or "Repository checks passed.")
sys.exit(1 if problems else 0)
