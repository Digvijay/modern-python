import os
from concurrent import interpreters

seen = []


def note(bird: str) -> tuple[int, list[str]]:
    seen.append(bird)
    return os.getpid(), seen


if __name__ == "__main__":
    other = interpreters.create()
    here, there = note("robin"), other.call(note, "wren")
    print("same process:", here[0] == there[0])
    print("seen here: ", here[1])
    print("seen there:", there[1])

    results = interpreters.create_queue()
    other.prepare_main(results=results)
    other.exec("results.put(sum(range(10)))")
    print("through a queue:", results.get())
    other.close()
