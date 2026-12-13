# Sequential baseline timings (slow-service /nutrition)

Plain synchronous httpx.get calls, one after another.

| Calls | Ingredients | Total time (s) |
| ----- | ----------- | -------------- |
| 1 | eggs | 1.087 |
| 3 | eggs, spinach, almonds | 3.043 |
| 5 | eggs, spinach, almonds, rice, chicken | 5.064 |
- async httpx (sequential awaits), 3 calls: 3.158 s
- async httpx (gather, 3 concurrent calls): 1.081 s

## Async Flask views (Unit 3 Lesson 9)
- GET /recipes/async-demo: 3 slow-service calls via httpx.AsyncClient +
  asyncio.gather inside one request. time_total ~1.14s (vs ~3s sequential).
- A blocking call inside an async view still costs full wall-clock time:
  a time.sleep(2) before the gather pushed one request to ~3.1s.
- Rule: async views overlap only the non-blocking I/O you actually await,
  for a single request. They do NOT speed up CPU or sync-blocking work,
  and they do NOT raise server-wide concurrency (that is the WSGI
  worker/thread count, not async def).

## Challenge: /recipes/summary (Unit 3 Lesson 10)
- Concurrent happy path (slow service up, 3 /nutrition calls, per-call
  timeout 1.5s): elapsed_seconds ~1.0-1.13s, client time_total ~1.0-1.14s,
  all 3 items source=slow-service.
- Dependency slow / timing out (one ingredient delayed past 1.5s):
  elapsed_seconds 1.51s, client time_total 1.52s, HTTP 200 with 2 items
  source=slow-service (real values) + 1 source=fallback (value null,
  error "timed out"). The per-call timeout caps the whole request near
  1.5s instead of blocking on the slow dependency.
