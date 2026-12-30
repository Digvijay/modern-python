"""Every line should appear once. Run it and count."""

import logging


def get_logger(name):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(name)s: %(message)s"))
    logger.addHandler(handler)
    return logger


def count(bird, number):
    log = get_logger("bird_import")
    log.info("%s: %d", bird, number)


count("robin", 3)
count("wren", 5)
count("owl", 1)
