def read_count(text):
    print(f"{text!r}:", end=" ")
    try:
        count = int(text)
    except ValueError:
        print("except", end=", ")
        return 0
    else:
        print("else", end=", ")
        return count
    finally:
        print("finally")


print("returned", read_count("7"))
print("returned", read_count("many"))
try:
    read_count(None)
except TypeError as error:
    print("TypeError reached the caller:", error)
