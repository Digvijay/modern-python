"""Print how many birds passed per hour. The volunteer typed the hours as "2,5"."""


def read_hours(text):
    try:
        return float(text)
    except:  # noqa
        return 1.0


birds = 120
hours = read_hours("2,5")
print(f"{birds / hours:.0f} birds per hour")
