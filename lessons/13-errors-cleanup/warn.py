import warnings


def old_total(counts):
    warnings.warn("old_total is replaced by sum and goes next year", DeprecationWarning, stacklevel=2)
    return sum(counts)


print(old_total([3, 2]))
