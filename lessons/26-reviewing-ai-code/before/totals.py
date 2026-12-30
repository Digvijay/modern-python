def total(reports):
    """Birds counted this year. A report has an id, a version and a count."""
    return sum(report["count"] for report in reports)
