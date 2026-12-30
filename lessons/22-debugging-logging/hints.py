"""Mistakes people bring along from other languages, and what Python 3.15 says about them."""

import traceback

for code in ("birds.push('owl')", "bird.toUpperCase()", "counts.put('owl', 1)"):
    birds, bird, counts = ["robin"], "robin", {"robin": 3}
    try:
        eval(code)
    except AttributeError as error:
        print(code)
        print("   str(error):", error)
        print("   traceback: ", traceback.format_exception_only(error)[-1].strip())
