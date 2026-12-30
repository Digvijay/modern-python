lines = ["robin,3", "wren,40", "owl,1", "teal,75", "heron,2"]


def read():
    for line in lines:
        print("  read ", line)
        yield line


def parse(rows):
    for row in rows:
        bird, count = row.split(",")
        print("  parse", bird)
        yield bird, int(count)


def flocks(sightings):
    return (bird for bird, count in sightings if count >= 10)


for bird in flocks(parse(read())):
    print("FLOCK:", bird)
    if bird == "teal":
        break
