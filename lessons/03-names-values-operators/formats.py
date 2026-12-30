bird, count, share, km = "robin", 1234, 0.256, 3.14159

print(f"{bird} {count}")
print(f"{km:.2f} km, {share:.1%}, {count:,} birds")
print(f"[{bird:<8}] [{bird:>8}] [{bird:^8}] [{count:08d}]")
print(f"{bird!r} {count = } {count:x} {{braces}}")
print("%s %d" % (bird, count), "{} {}".format(bird, count))
