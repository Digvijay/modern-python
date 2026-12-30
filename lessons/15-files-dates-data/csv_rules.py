import csv
import io

line = 'north bay,"Lind, Ana",3,"wet\r\nand ""very"" windy"\r\n'
print("split: ", line.split(","))
print("csv:   ", next(csv.reader(io.StringIO(line, newline=""))))


def write(newline):
    raw = io.BytesIO()
    with io.TextIOWrapper(raw, encoding="utf-8", newline=newline, write_through=True) as file:
        csv.writer(file).writerows([["robin", 3], ["wren", 2]])
        return raw.getvalue()


print('newline="":  ', write(""))
print("on Windows:  ", write("\r\n"))
print("read back:   ", list(csv.reader(io.StringIO(write("\r\n").decode(), newline=""))))
