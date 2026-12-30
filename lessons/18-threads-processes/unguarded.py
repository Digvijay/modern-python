from concurrent.futures import ProcessPoolExecutor

from work import missed_birds

with ProcessPoolExecutor(2) as pool:
    print(list(pool.map(missed_birds, ["site 01", "site 02"])))
