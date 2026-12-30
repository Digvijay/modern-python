def total(reports):
    """Birds counted this year. Only the latest version of each report counts."""
    latest = {}
    for report in reports:
        latest[report["id"]] = report
    return sum(report.get("count") or 0 for report in latest.values())
