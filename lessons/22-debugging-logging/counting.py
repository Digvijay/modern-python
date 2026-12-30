import os
import time


def count_one(done):
    time.sleep(0.05)
    return done + 1


def main():
    print(os.getpid(), flush=True)
    done = 0
    while True:
        done = count_one(done)


main()
