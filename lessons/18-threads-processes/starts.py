import multiprocessing
from concurrent.futures import ProcessPoolExecutor

settings = {"minimum": 1}


def minimum_in_worker(_) -> int:
    return settings["minimum"]


if __name__ == "__main__":
    settings["minimum"] = 5
    print("default here:", multiprocessing.get_start_method())
    for method in multiprocessing.get_all_start_methods():
        context = multiprocessing.get_context(method)
        with ProcessPoolExecutor(1, mp_context=context) as pool:
            print(f"{method:<10} the worker sees minimum =", *pool.map(minimum_in_worker, [0]))

    try:
        with ProcessPoolExecutor(1) as pool:
            print(*pool.map(lambda birds: birds * 2, [3]))
    except Exception as error:
        print("a lambda:", type(error).__name__)
