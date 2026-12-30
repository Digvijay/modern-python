from unicodedata import normalize

short = "é"
long = normalize("NFD", short)
print(short, long, short == long, len(short), len(long))
print(normalize("NFC", long) == short)

print("ß".upper(), "Weißstorch".lower() == "WEISSSTORCH".lower(), "Weißstorch".casefold() == "WEISSSTORCH".casefold())
print(len("👩‍🔬"), "👩‍🔬".encode("utf-8")[:4])
