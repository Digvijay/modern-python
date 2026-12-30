"""Reads report files. An assistant wrote it last month."""

import logging

logging.basicConfig(level=logging.INFO)


def read_lines(path):
    with open(path, encoding="utf-8") as file:
        lines = file.read().splitlines()
    logging.info(f"Read {len(lines)} lines")
    return lines
