"""Give every site its own copy of a checklist, then tick off birds. Run it and look at the last line."""


def new_site(name, checklist={"robin": False, "wren": False}):
    return {"name": name, "checklist": checklist}


def tick(site, bird):
    site["checklist"][bird] = True


north = new_site("north bay")
south = new_site("south bay")
tick(north, "robin")

print(north)
print(south)