"""What the first volunteer does with report.py."""

from report import parse_line, send_report, totals
from server import CountServer

lines = ["robin; 3", "wren; 5", "robin; 2"]
print("robins should be 5:", totals(lines)["robin"])
print("this should be refused:", parse_line("robin; -3"))
try:
    print("accepted:", send_report("north bay", lines, CountServer()))
except AttributeError as error:
    print("AttributeError:", error)
