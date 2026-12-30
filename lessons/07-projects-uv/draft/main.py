import sys

sys.path.append("src")

from birdreport.report import render

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as file:
        print(render(file.read()))
