def note(bird, seen=[]):
    seen.append(bird)
    return seen


print("before any call:", note.__defaults__)
print(note("robin"))
print(note("wren"))
print("after two calls:", note.__defaults__)