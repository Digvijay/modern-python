print(f"{7 / 2 = }, {6 / 2 = }, {7 // 2 = }, {7 % 2 = }, {2 ** 10 = }")
print(f"{-7 // 2 = }, {-7 % 2 = }, {divmod(17, 5) = }")
print(f"{int(-3.7) = }, {round(2.5) = }, {round(3.5) = }")
print(f"{'ab' * 3 = }, {[0] * 3 = }, {[1] + [2] = }")
print(f"{3 < 5 < 9 = }, {1 == 1.0 = }, {'1' == 1 = }")
print(f"{'ow' in 'owl' = }, {'owl' in ['owls'] = }, {'x' not in 'owl' = }")
print(f"{0 or 5 = }, {3 and 5 = }, {'' or 'none' = }, {not 0 = }")
print(f"{6 & 3 = }, {6 | 3 = }, {6 ^ 3 = }, {1 << 4 = }")

count = 7
size = "flock" if count >= 5 else "few"
print(size)
if (double := count * 2) > 10:
    print("walrus:", double)
