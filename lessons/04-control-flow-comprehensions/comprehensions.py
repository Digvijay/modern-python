sightings = [("gull", 4), ("tern", 0), ("plover", 7), ("gull", 2)]

print([bird.upper() for bird, count in sightings if count > 0])
print({bird for bird, count in sightings if count > 0} == {"gull", "plover"})
print({bird: len(bird) for bird, _ in sightings})
print(sum(count for _, count in sightings))

print(["many" if count > 5 else "few" for _, count in sightings])

days = [["gull", "tern"], ["owl"]]
print([bird for day in days for bird in day])
print([*day for day in days])

forms = [{"gull": 4}, {"gull": 6, "owl": 1}]
print({**form for form in forms})
