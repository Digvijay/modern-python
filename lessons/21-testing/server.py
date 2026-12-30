"""Stands in for the course's count server. It checks what it receives, as a real one would."""


class CountServer:
    def submit(self, site: str, totals: dict[str, int]) -> dict[str, int]:
        if not site:
            raise ValueError("a report needs a site")
        return {"accepted": len(totals)}
