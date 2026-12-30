import math
from decimal import Decimal

legs = [0.4, 0.3, 0.1]
walked = 0.0
for leg in legs:
    walked += leg

print("loop:   ", walked)
print("sum():  ", sum(legs))
print("rounded:", f"{walked:.1f}")
print("close?  ", math.isclose(walked, 0.8))
print("Decimal:", Decimal("0.4") + Decimal("0.3") + Decimal("0.1"))
print("from float:", Decimal(0.1))
print("whole numbers have no limit:", 2**100)
