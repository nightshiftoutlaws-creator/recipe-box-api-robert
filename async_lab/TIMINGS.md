# Sequential baseline timings (slow-service /nutrition)

Plain synchronous httpx.get calls, one after another.

| Calls | Ingredients | Total time (s) |
| ----- | ----------- | -------------- |
| 1 | eggs | 1.087 |
| 3 | eggs, spinach, almonds | 3.043 |
| 5 | eggs, spinach, almonds, rice, chicken | 5.064 |
