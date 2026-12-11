"""Threaded baseline: run three nutrition lookups concurrently with threads.

Starts one thread per GET /nutrition/<ingredient> against the slow-service,
joins them all, and prints the total wall-clock time for the batch.
"""

import threading
import time

import httpx

BASE_URL = "http://127.0.0.1:5001"
INGREDIENTS = ["eggs", "spinach", "almonds"]


def fetch(ingredient, results, index):
    response = httpx.get(BASE_URL + "/nutrition/" + ingredient)
    response.raise_for_status()
    results[index] = response.status_code


def main():
    results = [None] * len(INGREDIENTS)
    threads = [
        threading.Thread(target=fetch, args=(ing, results, i))
        for i, ing in enumerate(INGREDIENTS)
    ]
    start = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    end = time.perf_counter()
    print(
        "Total time: %.3f seconds for %d threaded calls"
        % (end - start, len(INGREDIENTS))
    )


if __name__ == "__main__":
    main()
