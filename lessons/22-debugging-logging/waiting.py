import faulthandler
import os
import queue
import sys
import threading

jobs = queue.Queue()
totals = {"robin": 0, "wren": 0}


def worker():
    while True:
        bird = jobs.get()
        totals[bird] += 1
        jobs.task_done()


def main():
    print(os.getpid(), flush=True)
    if "--watch" in sys.argv:
        faulthandler.dump_traceback_later(2, exit=True)
    threading.Thread(target=worker, daemon=True).start()
    for bird in ("robin", "heron", "wren"):
        jobs.put(bird)
    jobs.join()
    print(totals)


main()
