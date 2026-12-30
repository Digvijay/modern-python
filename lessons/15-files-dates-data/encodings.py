from pathlib import Path

name = "Zoë"
print("utf-8: ", name.encode("utf-8"))
print("cp1252:", name.encode("cp1252"))

file = Path(__file__).with_name("volunteers.csv")
try:
    file.read_text()
except UnicodeDecodeError as error:
    print(error)


def observer(**how):
    return file.read_text(**how).splitlines()[2].split(",")[1]


print("ignore:       ", observer(errors="ignore"))
print("replace:      ", observer(errors="replace"))
print("cp1252:       ", observer(encoding="cp1252"))
print("the reverse:  ", name.encode("utf-8").decode("cp1252"))
print("byte order mark:", b"\xef\xbb\xbfsite,count".decode("utf-8").split(","))
print("utf-8-sig:      ", b"\xef\xbb\xbfsite,count".decode("utf-8-sig").split(","))
