from itertools import product

yes_no = (False, True)
rows = list(product(yes_no, yes_no, (None, "2 June"), (None, {"robin": 3}), (None, "fog")))


def makes_sense(done, cancelled, date, counts, reason):
    planned = not done and not cancelled and date and not counts and not reason
    finished = done and not cancelled and counts and not date and not reason
    called_off = cancelled and not done and reason and not date and not counts
    return bool(planned or finished or called_off)


print("rows you can write:", len(rows))
print("rows that make sense:", sum(makes_sense(*row) for row in rows))
