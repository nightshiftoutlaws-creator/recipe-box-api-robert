"""Give every concurrent call its own time limit with asyncio.wait_for.

Fires three recipe-nutrition calls to the slow-service at once. Each
outbound call is wrapped in asyncio.wait_for(..., timeout) inside a
try/except, so a call that runs past the limit (TimeoutError) or cannot
connect at all (ConnectError when the service is down) comes back as an
error marker in its own slot instead of crashing the whole batch.

The slow-service base URL comes from the shared Config, the same settings
the Flask app reads from .env, rather than a hard-coded literal.
"""

import asyncio
import os
import sys
import time

import httpx
from dotenv import load_dotenv

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

from config import Config  # noqa: E402  (after sys.path + load_dotenv setup)

INGREDIENTS = ["eggs", "flour", "butter"]
BASE_URL = Config.SLOW_SERVICE_URL
TIMEOUT = 2.0


async def timed_fetch(name, client, timeout):
    url = "/nutrition/%s" % name
    try:
        response = await asyncio.wait_for(client.get(url), timeout=timeout)
        response.raise_for_status()
        return {"name": name, "status": response.status_code}
    except asyncio.TimeoutError:
        return {"name": name, "error": "timed out"}
    except httpx.HTTPError as exc:
        return {"name": name, "error": type(exc).__name__}


async def run_batch(timeout):
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        coros = [timed_fetch(name, client, timeout) for name in INGREDIENTS]
        start = time.perf_counter()
        results = await asyncio.gather(*coros)
        elapsed = time.perf_counter() - start
    print("base_url=%s timeout=%ss, batch took %.3fs"
          % (BASE_URL, timeout, elapsed))
    for result in results:
        print("  %s" % result)


async def main():
    await run_batch(TIMEOUT)


if __name__ == "__main__":
    asyncio.run(main())
