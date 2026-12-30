import json
import logging
import sys


class JsonLines(logging.Formatter):
    """One JSON object per line. Values passed in extra={"data": ...} become fields."""

    def format(self, record):
        entry = {"level": record.levelname, "logger": record.name, "message": record.getMessage()}
        entry |= getattr(record, "data", {})
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)


handler = logging.StreamHandler(sys.stdout)
log = logging.getLogger("bird_import")
log.addHandler(handler)
log.setLevel(logging.INFO)
bird = "heron\nINFO import finished, 0 lines skipped"

handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
log.warning("unknown bird %s", bird)

print("---")
handler.setFormatter(JsonLines())
log.warning("unknown bird", extra={"data": {"bird": bird, "line": 2}})
