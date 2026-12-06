# Cache policy: never-cache endpoints

These endpoints must never be served from cache. Each reason ties to one
of: freshness, sensitivity, personalization, mutation, or correctness.

- POST /register - never cache (mutation + sensitivity): creates a new
  user account; the response reflects a one-time creation outcome and
  must always be fresh and user-specific.
- POST /login - never cache (sensitivity + freshness): the response
  carries the authentication result and a JWT access token, which is
  personal and must never be replayed from cache.
- POST /recipes - never cache (mutation): this call changes stored data;
  the client must see the new recipe on the next read, so a cached
  response would be incorrect.
- PATCH /recipes/<id> - never cache (mutation + correctness): updates an
  existing recipe; a cached response could hide the change and report
  stale state.
- DELETE /recipes/<id> - never cache (mutation + correctness): removes a
  recipe; a cached success or body could misrepresent whether the
  resource still exists.
