habitat = "meadow"

if habitat == "reeds" or "marsh":
    print("wet, says the first test")
if habitat in ("reeds", "marsh"):
    print("wet, says the second test")

print(f"{-2 ** 2 = }")
print(f"{not 1 == 2 = }")
print(f"{True or True and False = }")
print(f"{1 < 2 == True = }, {(1 < 2) == True = }")
