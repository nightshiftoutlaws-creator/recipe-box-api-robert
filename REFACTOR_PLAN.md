# Recipe-box refactor plan (BE105 Unit 1)

## Why: the single-file costs (observed in BE104)
- Import = run: importing app.py fires load_dotenv, Flask init, every route
  decorator, and a full pbkdf2 _DUMMY_HASH, and requires a populated .env.
  One-off scripts paid this cost and broke on missing config.
- Caution tax: adding the admin role touched guards, login, schema, and the
  token helper in one file; had to re-run the whole request matrix each time
  because nothing guaranteed isolation.
- Mixed reasons to change: config, infra, security policy, and routes share
  one file, so unrelated work collides in diffs and in the mental model.

## Responsibilities in app.py (count: 9)
1. Load config from the environment
2. Create/configure the Flask app
3. DB connection lifecycle (get_db, teardown)
4. Serialize rows to JSON (recipe_to_dict, user_to_dict)
5. Authentication middleware (require_auth, optional_auth)
6. Authorization middleware (require_recipe_access)
7. User account routes (register, login)
8. Recipe CRUD routes
9. Server startup (__main__ block)

## Target package layout
Dependency direction: features (users, recipes) import from auth; auth never
imports from features. One-way, no cycle.

## Acceptance contract (MUST NOT change; verified live in BE104)
Accounts:
- POST /register valid -> 201, no password_hash in body
- POST /register missing field -> 400
- POST /register duplicate -> 409, generic message
- POST /login correct -> 200 + access_token
- POST /login wrong pw OR unknown user -> 401, identical body for both
- POST /login missing field -> 400

Reads:
- GET /recipes anon -> 200, public only
- GET /recipes user -> 200, public + own private
- GET /recipes/<id> private, non-owner/anon -> 404 (identical to missing)
- GET /recipes/<id> private, owner -> 200

Writes:
- POST/PATCH/DELETE no/invalid/expired token -> 401 (distinct codes:
  token_invalid vs token_expired)
- POST /recipes valid -> 201, records owner
- PATCH/DELETE non-owner non-admin -> 403, data unchanged
- PATCH/DELETE owner -> 200/204
- PATCH/DELETE admin, any recipe -> 200/204 (bypass on WRITES only)
- PATCH/DELETE missing recipe -> 404 (before the owner/admin decision)

Forgery (stay closed):
- alg=none -> 401
- wrong-secret signature -> 401
- real token with role edited to admin -> 401

Documented asymmetry to preserve: admin can DELETE a private recipe but
cannot READ it. Deliberate (see SECURITY_NOTES.md). The refactor keeps it.
