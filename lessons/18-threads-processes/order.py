import dis
import threading
import time

totals = {"birds": 0}


def slow_answer(birds):
    time.sleep(0.1)
    return birds


def add(birds):
    totals["birds"] += slow_answer(birds)


def add_later(birds):
    answer = slow_answer(birds)
    totals["birds"] += answer


def total_of(step) -> int:
    totals["birds"] = 0
    threads = [threading.Thread(target=step, args=(10,)) for _ in range(5)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return totals["birds"]


print("five threads add 10 each")
print("  add:      ", total_of(add))
print("  add_later:", total_of(add_later))
print("the steps of add:")
for step in dis.get_instructions(add):
    if step.opname in ("BINARY_OP", "CALL", "STORE_SUBSCR"):
        print("  ", step.opname, step.argrepr)
