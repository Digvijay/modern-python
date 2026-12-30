import sys

lazy import httpx

if "--help" in sys.argv:
    print("usage: lazy.py SITE")
    raise SystemExit
print(httpx.get(f"http://localhost:6230/{sys.argv[1]}").text)
