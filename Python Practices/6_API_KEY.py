#first run this in terminal $env:MY_SECRET = "abc123xyz"

import os

key = os.environ.get("MY_SECRET")
if key is None:
    print("MY_SECRET is not set")
else:
    print(f"MY_SECRET is {key[0:3]}...")