"""Volunteers may adjust a count with a small formula, for example "count * 2" when they saw half of the bay."""


def adjust(count, formula):
    return eval(formula, {"count": count})


print(adjust(12, "count * 2"))
print(adjust(12, "count + 3"))
print(adjust(12, "print('any function can be called here')"))
