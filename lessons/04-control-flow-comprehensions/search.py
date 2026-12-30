def report(birds):
    for bird in birds:
        if bird == "owl":
            print("found an owl")
            break
    else:
        print("looked at all of them, no owl")


report(["gull", "owl", "tern"])
report(["gull", "tern"])
report([])
