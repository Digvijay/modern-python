import json
import pickle


class Note:
    def __reduce__(self):
        return print, ("this line was printed by loading a file",)


received = pickle.dumps(Note())
print("the file is", len(received), "bytes")
print("we got:", pickle.loads(received))

try:
    json.loads(received)
except ValueError as error:
    print("json:", type(error).__name__)
