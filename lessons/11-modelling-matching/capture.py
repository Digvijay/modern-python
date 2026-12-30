DONE = "done"


def is_done(visit):
    match visit:
        case {"status": DONE}:
            print("  DONE is now", repr(DONE))
            return True
    return False


print(is_done({"status": "lost"}))

top_level = """
match "lost":
    case DONE:
        print("done")
    case "lost":
        print("lost")
"""
try:
    exec(top_level)
except SyntaxError as error:
    print("SyntaxError:", error.msg)
