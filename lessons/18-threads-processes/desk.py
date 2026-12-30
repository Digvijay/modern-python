import queue
import threading
import time

reports: queue.Queue[tuple[str, int]] = queue.Queue(maxsize=5)
totals: dict[str, int] = {}


def volunteer(site: str) -> None:
    for birds in (3, 4, 5):
        time.sleep(0.01)  # walking and looking
        reports.put((site, birds))


def desk() -> None:
    """The only thread that touches the totals."""
    while True:
        try:
            site, birds = reports.get()
        except queue.ShutDown:
            return
        totals[site] = totals.get(site, 0) + birds


clerk = threading.Thread(target=desk)
clerk.start()
volunteers = [threading.Thread(target=volunteer, args=(site,)) for site in ("north bay", "mill pond", "old quarry")]
for thread in volunteers:
    thread.start()
for thread in volunteers:
    thread.join()
reports.shutdown()  # no more reports; the desk finishes what is waiting
clerk.join()
print(dict(sorted(totals.items())))
