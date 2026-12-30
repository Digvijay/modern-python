import sys
import threading

THREADS, ROUNDS = 8, 200_000


def run(step) -> int:
    """Let eight threads count together, and return what the counter says at the end."""
    counter = {"birds": 0}

    def work() -> None:
        for _ in range(ROUNDS):
            step(counter)

    threads = [threading.Thread(target=work) for _ in range(THREADS)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return counter["birds"]


def add_a_number(counter):
    counter["birds"] += 1


def add_a_text(counter):
    counter["birds"] += int("1")


lock = threading.Lock()


def add_with_a_lock(counter):
    with lock:
        counter["birds"] += int("1")


print("GIL:", sys._is_gil_enabled(), "| expected:", THREADS * ROUNDS)
for step in (add_a_number, add_a_text, add_with_a_lock):
    print(f"{step.__name__:<16}", *(f"{run(step):>9}" for _ in range(3)))
