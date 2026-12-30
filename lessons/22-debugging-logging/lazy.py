import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("lazy")


class Report:
    rendered = 0

    def __str__(self):
        Report.rendered += 1
        return "a report of 40,000 lines"


report = Report()
log.debug(f"sending {report}")
print("after an f-string:", Report.rendered)
log.debug("sending %s", report)
print("after an argument:", Report.rendered)
log.info("sent %s to %s", report)
print("the program goes on")
