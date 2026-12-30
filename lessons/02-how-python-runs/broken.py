"""Prints the route for today. The extra site is missing. Why?"""

from registry import SITES

lazy import extra_sites  # start-up was slow, so an assistant made the imports lazy

print("sites to visit:", SITES)
