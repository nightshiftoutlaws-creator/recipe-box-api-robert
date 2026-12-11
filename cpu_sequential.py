"""Sequential pure-Python CPU benchmark (no I/O): time one big count loop."""

import time

N = 30_000_000


def count_to(n):
    total = 0
    for i in range(n):
        total += i
    return total


if __name__ == "__main__":
    start = time.perf_counter()
    count_to(N)
    end = time.perf_counter()
    print("Sequential CPU time: %.3f seconds" % (end - start))
