"""Write to every volunteer who has not reported yet, and to nobody else. The test passes. The function is wrong."""

from unittest.mock import Mock


class Mailer:
    """Stands in for the program that sends the messages."""

    def send(self, address, text):
        raise ConnectionError("no messages from a test, please")


def remind(volunteers, mailer):
    for person in volunteers:
        if person["reported"]:
            mailer.send(person["email"], "Please send us your bird count")


def test_late_volunteers_are_reminded():
    mailer = Mock()
    volunteers = [
        {"email": "ana@example.org", "reported": True},
        {"email": "ben@example.org", "reported": False},
    ]
    remind(volunteers, mailer)
    assert mailer.send.called
    assert mailer.send.call_count == 1
