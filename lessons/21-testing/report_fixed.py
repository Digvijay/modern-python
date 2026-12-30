"""Turn the lines of one volunteer into totals, and send them."""

from server import CountServer


def parse_line(line: str) -> tuple[str, int]:
    """Read "robin; 3" as ("robin", 3). A negative count or a missing name raises ValueError."""
    bird, text = line.split(";")
    count = int(text)
    if count < 0:
        raise ValueError(f"a count cannot be negative: {line!r}")
    if not bird.strip():
        raise ValueError(f"a bird needs a name: {line!r}")
    return bird.strip().lower(), count


def totals(lines: list[str]) -> dict[str, int]:
    """Add up the counts for each bird."""
    result: dict[str, int] = {}
    for line in lines:
        bird, count = parse_line(line)
        result[bird] = result.get(bird, 0) + count
    return result


def send_report(site: str, lines: list[str], server: CountServer) -> int:
    """Send the totals and return how many species the server accepted."""
    answer = server.submit(site, totals(lines))
    return answer["accepted"]
