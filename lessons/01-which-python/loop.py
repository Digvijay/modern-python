import sys
import time

start = time.perf_counter()
birds = 0
for visit in range(10_000_000):
    birds += visit % 7
seconds = time.perf_counter() - start
print(f"{sys.implementation.name:8} {sys.version.split()[0]:8} {seconds:.2f} seconds")
