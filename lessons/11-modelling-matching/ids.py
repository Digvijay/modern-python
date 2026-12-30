from typing import NewType

SiteId = NewType("SiteId", int)
VisitId = NewType("VisitId", int)


def cancel(visit: VisitId) -> str:
    return f"visit {visit} cancelled"


site = SiteId(14)
print(cancel(site))
print(type(site))
