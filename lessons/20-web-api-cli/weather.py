"""A stand-in for another service. Like many older libraries, it blocks while it waits."""

import time


def current(site: str) -> str:
    time.sleep(0.2)
    if site not in ("north bay", "mill pond"):
        raise ConnectionError(f"no answer from http://weather.internal:9000/now?site={site}&key=demo-key-7")
    return "light rain"
