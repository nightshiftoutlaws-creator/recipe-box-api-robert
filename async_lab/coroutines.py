import asyncio
import time


async def worker_a():
    print("A: start")
    time.sleep(1)  # BLOCKING: stalls the whole event loop, no await/yield
    print("A: after sleep")
    await asyncio.sleep(1)
    print("A: end")


async def worker_b():
    print("B: start")
    await asyncio.sleep(1)
    print("B: after sleep")
    await asyncio.sleep(1)
    print("B: end")


async def main():
    start = time.perf_counter()
    await asyncio.gather(worker_a(), worker_b())
    print("total: %.3f seconds" % (time.perf_counter() - start))


if __name__ == "__main__":
    asyncio.run(main())
