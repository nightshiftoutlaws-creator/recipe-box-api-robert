import asyncio


async def worker():
    print("worker start")
    await asyncio.sleep(1)
    print("worker end")


async def main():
    print("main start")
    await worker()
    print("main end")


if __name__ == "__main__":
    asyncio.run(main())
