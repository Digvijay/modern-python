"""Reads report files. It logs, and leaves the configuration to the program that uses it."""

import logging
from pathlib import Path

log = logging.getLogger(__name__)


def read_lines(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    log.debug("read %d lines from %s", len(lines), path.name)
    return lines
