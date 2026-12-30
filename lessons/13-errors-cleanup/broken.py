"""A lock file stops two imports from running at the same time. The first report is bad, the second is fine."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


@contextmanager
def only_one_import(folder):
    lock = Path(folder, "import.lock")
    lock.touch(exist_ok=False)
    yield
    lock.unlink()


with TemporaryDirectory(dir=".", prefix=".scratch-") as folder:
    for count in ("many", "7"):
        try:
            with only_one_import(folder):
                print("counted", int(count))
        except ValueError as error:
            print("rejected:", error)
        except FileExistsError:
            print("stopped: another import is running")
