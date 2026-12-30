import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from work import SITES, missed_birds


def main() -> None:
    start = time.perf_counter()
    birds = sites = 0
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(missed_birds, site) for site in SITES]
        for job in as_completed(jobs):
            try:
                birds += job.result()
                sites += 1
            except ValueError as error:
                print("skipped:", error)

    print(f"{birds} birds missed at {sites} sites")
    print(f"done in {time.perf_counter() - start:.1f} seconds with 4 processes")


if __name__ == "__main__":
    main()
