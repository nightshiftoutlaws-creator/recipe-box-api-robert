# DRAFT: When to use sequential vs threads vs async

A decision rule grounded in this lesson's own measurements (slow-service
HTTP calls and a pure-Python CPU loop).

## Synchronous (sequential)
Choose when the work is a single call or a short dependency chain where
each step needs the previous result, or when simplicity matters more than
shaving time. It fits because there is nothing independent to overlap, so
concurrency would only add machinery. Not threads or async: with no
independent waits to overlap, they add complexity for no speed.

## Threads
Choose when you have a handful of independent I/O-bound operations (such
as several HTTP calls) and want them to overlap with minimal changes to
ordinary blocking code. Measured: 3 sequential HTTP calls went 3.08s to
1.08s with threads, because the GIL is released during the blocking
network wait, so the waits run concurrently. Not sequential: that wastes
time stacking independent waits. Not async: threads let you keep plain
blocking libraries; reach for async when you need very high concurrency,
where one thread per task gets expensive.

## Async (asyncio)
Choose when you have many concurrent I/O-bound operations and want to
overlap them cheaply in a single thread using non-blocking libraries. One
event loop can juggle thousands of awaiting tasks without a thread each,
so it scales past the thread model for high-concurrency I/O. Not
sequential: independent waits should overlap. Not threads: at large scale
threads cost memory and context-switching that the event loop avoids.

## Note on CPU-bound work
Neither threads nor async give real parallelism for CPU-bound Python
(measured: 1.09s sequential vs 1.05s threaded, essentially unchanged)
because the GIL serializes bytecode; CPU-bound work usually points toward
multiple processes for true parallelism, but processes are out of scope
for this lesson.
