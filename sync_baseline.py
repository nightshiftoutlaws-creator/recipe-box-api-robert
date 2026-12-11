"""Synchronous baseline: time three sequential nutrition lookups.

Calls the slow-service at http://127.0.0.1:5001 once per ingredient, one
after another, and prints the total wall-clock time for the batch.
"""

import time

import httpx

BASE_URL = "http://127.0.0.1:5001"
INGREDIENTS = ["eggs", "spinach", "almonds"]


def main():
    start = time.perf_counter()
    for ingredient in INGREDIENTS:
        response = httpx.get(BASE_URL + "/nutrition/" + ingredient)
        response.raise_for_status()
    end = time.perf_counter()
    print(
        "Total time: %.3f seconds for %d calls"
        % (end - start, len(INGREDIENTS))
    )


if __name__ == "__main__":
    main()
