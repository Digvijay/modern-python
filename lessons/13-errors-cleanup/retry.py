import time


class Server:
    """Stands in for a real one: refuses two calls, then answers. Always rejects an empty report."""

    def __init__(self):
        self.calls = 0

    def upload(self, report):
        self.calls += 1
        if not report:
            raise ValueError("the report is empty")
        if self.calls < 3:
            raise ConnectionError("connection refused")
        return "stored"


def retry_everything(action, attempts=4):
    for _ in range(attempts):
        try:
            return action()
        except Exception:
            time.sleep(0.1)


def retry_what_may_pass(action, attempts=4):
    for attempt in range(attempts):
        try:
            return action()
        except ConnectionError, TimeoutError:
            if attempt == attempts - 1:
                raise
            time.sleep(0.1 * 2**attempt)


for retry in (retry_everything, retry_what_may_pass):
    for report in ("robin,3", ""):
        server = Server()
        try:
            result = retry(lambda: server.upload(report))
        except ValueError as error:
            result = f"ValueError: {error}"
        print(f"{retry.__name__:19} {report!r:9} calls: {server.calls}  result: {result}")
