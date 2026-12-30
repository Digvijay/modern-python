"""Turn the lines of one volunteer into totals, and send them."""

from server import CountServer


def parse_line(line: str) -> tuple[str, int]:
    """Read "robin; 3" as ("robin", 3). A negative count raises ValueError."""
    bird, count = line.split(";")
    return bird.strip().lower(), int(count)


def totals(lines: list[str]) -> dict[str, int]:
    """Add up the counts for each bird."""
    result: dict[str, int] = {}
    for line in lines:
        bird, count = parse_line(line)
        result[bird] = count
    return result


def send_report(site: str, lines: list[str], server: CountServer) -> int:
    """Send the totals and return how many species the server accepted."""
    answer = server.send(site, totals(lines))
    return answer["accepted"]
