line = "  Robin; wren ;OWL;; "

print(line.strip().split(";"))
print("a  b   c".split(), "a  b".split(" "))
print([part.strip().lower() for part in line.split(";") if part.strip()])
print(" | ".join(["robin", "wren"]), "north=12=x".partition("="))
print("robin.csv".removesuffix(".csv"), "robin".replace("r", "R"), "robin".find("x"))
print("robin".startswith(("ro", "wr")), "12".isdigit(), "7".zfill(3), "wren".upper())

bird = "robin"
bird.upper()
print(bird)
try:
    bird[0] = "R"
except TypeError as error:
    print(error)

print("C:\\new\nline", r"C:\new\nline")
