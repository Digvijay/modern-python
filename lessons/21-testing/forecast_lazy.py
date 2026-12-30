lazy from weather import fetch


def headline(site):
    return fetch(site).upper()
