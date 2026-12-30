def describe(command):
    match command.split():
        case ["add", bird, count]:
            return f"add {count} of {bird}"
        case ["list"] | ["ls"]:
            return "show everything"
        case []:
            return "nothing typed"
        case _:
            return "unknown command"


for command in ("add gull 4", "ls", "", "add gull"):
    print(repr(command), "->", describe(command))
