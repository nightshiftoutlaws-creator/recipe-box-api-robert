"""Give every call a time limit: wrap an async HTTP call in asyncio.wait_for.

Hits the slow-service /nutrition endpoint (about 1s) under two timeouts: a
tight one that fires asyncio.TimeoutError, and a generous one that
succeeds. Catches the timeout and prints "timed out" instead of crashing.
"""

import asyncio

import httpx

URL = "http://127.0.0.1:5001/nutrition/eggs"


async def fetch():
    async with httpx.AsyncClient() as client:
        response = await client.get(URL)
        response.raise_for_status()
        return response.status_code


async def attempt(timeout):
    try:
        result = await asyncio.wait_for(fetch(), timeout=timeout)
        print("timeout=%ss -> ok, status %s" % (timeout, result))
    except asyncio.TimeoutError:
        print("timeout=%ss -> timed out" % timeout)


async def main():
    await attempt(0.3)   # too short: the ~1s call is cancelled
    await attempt(2.0)   # generous: the call completes


if __name__ == "__main__":
    asyncio.run(main())
