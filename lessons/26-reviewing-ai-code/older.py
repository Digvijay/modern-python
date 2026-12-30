"""Correct in 2015. It still runs."""

import os.path
from datetime import datetime
from typing import Dict, List, Optional


def newest(folders: List[str], limit: Optional[int] = None) -> Dict[str, str]:
    found = {}
    for folder in folders[:limit]:
        found[folder] = os.path.join(folder, "report-%s.csv" % datetime.utcnow().year)
    return found


print(newest(["north-bay"]))
