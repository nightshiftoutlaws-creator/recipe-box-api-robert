# When to use sequential vs threads vs async

A decision rule grounded in this unit's measurements: three slow HTTP
calls to the local slow-service, plus a pure-Python CPU loop.

## Measured evidence (3 slow HTTP calls)
- Sequential sync (blocking httpx.get): ~3.0s
- Threaded (one thread per call): ~1.08s
- Async, sequential awaits (await each in turn): ~3.158s - no benefit
- Async, concurrent with asyncio.gather: ~1.081s
- CPU loop: sequential ~1.09s vs threaded ~1.05s (GIL, no speedup)

## Synchronous (sequential)
Choose when the work is a single call or a short dependency chain where
each step needs the previous result, or when simplicity beats speed.
Nothing independent to overlap, so concurrency only adds machinery.

## Threads
Choose for a handful of independent I/O-bound operations when you want to
keep ordinary blocking code (requests, sync httpx) without rewriting it
as async. Measured: 3 blocking HTTP calls went ~3s to ~1.08s because the
GIL is released during the network wait, so the waits overlap. The cost
is OS threads (memory, context-switching) that gets expensive at high
concurrency.

## Async (asyncio + a non-blocking client)
Choose when you have independent I/O-bound requests, can use a
non-blocking client (httpx.AsyncClient), and want to overlap them cheaply
on one thread - this scales to high concurrency far better than a thread
per task. Measured: 3 concurrent calls via asyncio.gather ran in ~1.081s,
matching the threaded result but single-threaded through the event loop.

Important: async is NOT automatically concurrent. Awaiting each call
before starting the next (async-but-sequential) still ran ~3.158s, no
better than sync - the await just parks this one flow. The speedup only
appears when you schedule the coroutines together (asyncio.gather, or
create_task), so they are all in flight before you wait on any of them.

Async vs threads: both overlap I/O waits and both hit ~1.08s here. Reach
for async when you need many concurrent I/O operations (hundreds or
thousands) where a thread each is too costly, or when your stack is
already async; reach for threads when you want plain blocking libraries
with minimal rewrite and the concurrency is modest.

## Note on CPU-bound work
Neither threads nor async give real parallelism for CPU-bound Python
(measured ~1.09s vs ~1.05s, unchanged) because the GIL serializes
bytecode; CPU-bound work points toward multiple processes, which are out
of scope for this unit.

## Challenge: /recipes/summary (Unit 3 Lesson 10)
Async is the right fit for /recipes/summary because the work is three
independent, I/O-bound network waits of about 1s each; under
asyncio.gather on one event loop those waits overlap, so the endpoint
returns in ~1.0-1.13s instead of the ~3s a purely synchronous,
sequential version would take (one blocking call after another).
Threads would also overlap these I/O waits and land around the same ~1s
(CPython releases the GIL during network I/O), but async gets that result
on a single thread with far less overhead and scales to many concurrent
outbound calls without a thread (and its memory/context-switching) per
request. Async also made the per-call timeout and graceful fallback clean
to express with asyncio.wait_for, so one slow dependency capped the
request near 1.5s with two real values and one clearly marked fallback
instead of stalling the whole response.
