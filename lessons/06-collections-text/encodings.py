data = "Grünfink".encode("utf-8")
print(data, len(data))
print(data.decode("utf-8"), data.decode("cp1252"))

old = "Grünfink".encode("cp1252")
try:
    old.decode("utf-8")
except UnicodeDecodeError as error:
    print("UnicodeDecodeError:", error)
print(old.decode("utf-8", errors="replace"))
