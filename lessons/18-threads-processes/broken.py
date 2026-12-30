"""Three ringing teams take ring numbers from the same roll. No two birds may get the same number."""

import threading
import time

next_number = 1
issued = []


def take_ring():
    global next_number
    number = next_number
    time.sleep(0.001)  # write the number into the team's logbook
    next_number = number + 1
    issued.append(number)


def team():
    for _ in range(10):
        take_ring()


teams = [threading.Thread(target=team) for _ in range(3)]
for thread in teams:
    thread.start()
for thread in teams:
    thread.join()

print("rings issued:", len(issued))
print("different numbers:", len(set(issued)))
