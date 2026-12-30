from copy import deepcopy

form = {"site": "north bay", "notes": []}
shallow = form.copy()
deep = deepcopy(form)

shallow["site"] = "south bay"
shallow["notes"].append("windy")
print("form:   ", form)
print("shallow:", shallow)
print("deep:   ", deep)
