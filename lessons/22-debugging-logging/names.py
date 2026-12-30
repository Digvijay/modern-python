import warnings


def species(line):
    warnings.warn("species() will go in version 3, use bird_name()", DeprecationWarning, stacklevel=2)
    return line.split(";")[0]


def first_species(lines):
    return species(lines[0])
