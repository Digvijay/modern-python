"""Draws a prize for the volunteers. It uses one function of the draft."""

import random

import draft

print("busiest site:", draft.busiest(1)[0])
print("winning ticket:", random.randint(1, 1000))
