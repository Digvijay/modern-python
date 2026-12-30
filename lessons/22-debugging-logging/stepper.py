def share(bird, counts):
    total = sum(counts.values())
    breakpoint()
    return 100 * counts[bird] // total


counts = {"robin": 3, "wren": 5, "total": 8}
print("wren:", share("wren", counts), "per cent")
