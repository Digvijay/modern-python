ROUTES = frozendict({"Saturday": "north bay", "Sunday": "mill pond"})


def main() -> None:
    for day, site in ROUTES.items():
        print(f"{day}: {site}")
