"""Threaded pure-Python CPU benchmark: split the same total work across
threads. Shows the GIL prevents a real speedup on CPU-bound Python work.
"""

import threading
import time

N = 30_000_000
THREADS = 4


def count_to(n):
    total = 0
    for i in range(n):
        total += i
    return total


if __name__ == "__main__":
    chunk = N // THREADS
    threads = [
        threading.Thread(target=count_to, args=(chunk,))
        for _ in range(THREADS)
    ]
    start = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    end = time.perf_counter()
    print("Threaded CPU time: %.3f seconds" % (end - start))
