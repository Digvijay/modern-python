"""Prompt: "Write a small script for our bird count that fills in the evening form for two sites. Each form has a robin
count, an owl count that may be missing, and a list of notes. Print the forms and say whether the full route was walked."
"""

BLANK_FORM = {"site": "", "robins": 0, "owls": None, "notes": []}
ROUTE_KM = 0.8


def fill_in(site, robins, owls=None):
    """Return a completed copy of the blank form."""
    form = BLANK_FORM.copy()
    form["site"] = site
    form["robins"] = robins
    form["owls"] = owls
    return form


north = fill_in("north bay", 12, 0)
south = fill_in("south bay", 8)
south["notes"].append("too dark to look for owls")

for form in (north, south):
    owls = form["owls"] or "not counted"
    notes = ", ".join(form["notes"]) or "none"
    print(f"{form['site']}: robins {form['robins']}, owls {owls}, notes: {notes}")

walked = 0.0
for leg in (0.4, 0.3, 0.1):
    walked += leg
print(f"walked {walked:.1f} of {ROUTE_KM} km, full route: {walked >= ROUTE_KM}")
