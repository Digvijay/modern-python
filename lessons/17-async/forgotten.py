import asyncio

import radio


async def main() -> None:
    birds = radio.ask("station 1")
    print("without await:", type(birds).__name__)
    del birds
    print("with await:   ", await radio.ask("station 1"))


asyncio.run(main())
