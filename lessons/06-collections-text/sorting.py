rows = [("woods", 41), ("dunes", 9), ("harbour", 230), ("reeds", 41)]

print(sorted(rows))
print(sorted(rows, key=lambda row: row[1], reverse=True))
print(sorted(["10", "9", "41"]), sorted(["10", "9", "41"], key=int))
print(sorted(["wren", "Owl", "gull"]), sorted(["wren", "Owl", "gull"], key=str.casefold))

names = ["wren", "owl"]
print(names.sort(), names)
