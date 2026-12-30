def check(report):
    problems = []
    if not report.get("site"):
        problems.append(LookupError("no site"))
    for bird, count in report["counts"].items():
        if not isinstance(count, int):
            problems.append(TypeError(f"{bird}: {count!r} is not a number"))
        elif count < 0:
            problems.append(ValueError(f"{bird}: {count} is below zero"))
    if problems:
        raise ExceptionGroup("report 17", problems)


try:
    check({"site": "", "counts": {"robin": 3, "teal": "many", "owl": -1}})
except* LookupError as group:
    print("ask the volunteer:", *group.exceptions)
except* (TypeError, ValueError) as group:
    for problem in group.exceptions:
        print("correct by hand:  ", problem)
