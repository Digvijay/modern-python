from unittest.mock import Mock, create_autospec

from server import CountServer

loose = Mock()
strict = create_autospec(CountServer, instance=True)

for label, call in {
    "loose.send('north bay', {})": lambda: loose.send("north bay", {}),
    "strict.send('north bay', {})": lambda: strict.send("north bay", {}),
    "strict.submit('north bay')": lambda: strict.submit("north bay"),
    "strict.submit('north bay', {})": lambda: strict.submit("north bay", {}),
    "loose.submit.called_once_with(1)": lambda: loose.submit.called_once_with(1),
}.items():
    try:
        call()
        print(f"{label:<34} accepted")
    except (AttributeError, TypeError) as error:
        print(f"{label:<34} {type(error).__name__}: {error}")
