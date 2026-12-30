"""Print the bash blocks of a chapter as one script, to check that a reader can follow them in order.

Usage, from the repository root: python3 scripts/replay.py lessons/NN-name/README.md | bash
Compare the output with the chapter. Some blocks are meant to fail; the text says so.
"""

import re
import sys
from pathlib import Path

BLOCK = re.compile(r"^( *)```bash\n(.*?)^ *```", re.M | re.S)

text = Path(sys.argv[1]).read_text(encoding="utf-8")
print("exec 2>&1")
for block in BLOCK.finditer(text):
    line = text[: block.start()].count("\n") + 1
    code = "\n".join(row[len(block[1]):] for row in block[2].splitlines())
    print(f"echo; echo '#### line {line}'; cat <<'END_OF_BLOCK'\n{code}\nEND_OF_BLOCK\necho ---")
    print(f"{code}\n[ $? -eq 0 ] || echo '!!!! the last command failed'")