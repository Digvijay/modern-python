ROUTE_M = 800


def fill_in(site, robins, owls=None):
    """Return a new form with a notes list of its own."""
    return {"site": site, "robins": robins, "owls": owls, "notes": []}


north = fill_in("north bay", 12, 0)
south = fill_in("south bay", 8)
south["notes"].append("too dark to look for owls")

for form in (north, south):
    owls = "not counted" if form["owls"] is None else form["owls"]
    notes = ", ".join(form["notes"]) or "none"
    print(f"{form['site']}: robins {form['robins']}, owls {owls}, notes: {notes}")

walked_m = sum((400, 300, 100))
print(f"walked {walked_m} of {ROUTE_M} m, full route: {walked_m >= ROUTE_M}")
