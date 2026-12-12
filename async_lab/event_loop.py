"""Event-loop interleaving demo: healthy async sleeps vs one blocking call.

Run with: python async_lab/event_loop.py

Version 1 (healthy): every wait is `await asyncio.sleep(1)`, so each await
yields the loop and the two coroutines interleave; total ~2s.

Version 2 (stalled): worker_a's first wait is a blocking `time.sleep(1)`
with no await, which freezes the whole event loop so worker_b cannot even
start until worker_a yields later; interleaving collapses, total ~3s.
"""

import asyncio
import time


# --- Version 1: healthy (fully async) ---
async def healthy_a():
    print("A: start")
    await asyncio.sleep(1)
    print("A: after sleep")
    await asyncio.sleep(1)
    print("A: end")


async def healthy_b():
    print("B: start")
    await asyncio.sleep(1)
    print("B: after sleep")
    await asyncio.sleep(1)
    print("B: end")


# --- Version 2: stalled (one blocking time.sleep in worker_a) ---
async def stalled_a():
    print("A: start")
    time.sleep(1)  # BLOCKING: no await, stalls the whole event loop
    print("A: after sleep")
    await asyncio.sleep(1)
    print("A: end")


async def stalled_b():
    print("B: start")
    await asyncio.sleep(1)
    print("B: after sleep")
    await asyncio.sleep(1)
    print("B: end")


async def run_pair(label, coro_a, coro_b):
    print("--- %s ---" % label)
    start = time.perf_counter()
    await asyncio.gather(coro_a(), coro_b())
    print("total: %.3f seconds" % (time.perf_counter() - start))


async def main():
    await run_pair("healthy (all async sleeps)", healthy_a, healthy_b)
    print()
    await run_pair("stalled (blocking time.sleep in A)", stalled_a, stalled_b)


if __name__ == "__main__":
    asyncio.run(main())
