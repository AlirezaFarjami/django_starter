# Login timing oracle

Account existence leaks via response time on `POST /api/v1/auth/login/`.
Pre-existing; not introduced by the lockout work.

`users/v1/serializers.py` — `PasswordLoginSerializer.validate`:

```python
user = User.objects.filter(**{identifier.type.value: identifier.text}).first()
if not user or not user.check_password(attrs["password"]):
```

`or` short-circuits → no account means `check_password` never runs.

- account exists: ~300 ms (PBKDF2, measured)
- no account: ~1 ms

Same 400, same body, ~300x gap. Enumerate users with a stopwatch.
Defeats the point of making unknown identifiers lock like real ones.

Django `ModelBackend` guards this (ticket #20760). Serializer bypasses
`authenticate()`, so never inherits it.

## Fix

```python
if not user:
    User().set_password(attrs["password"])  # equalize timing
if not user or not user.check_password(attrs["password"]):
```

## Caveat

Dummy hash makes unknown-account attempts burn 300 ms CPU too → worsens
burst-flood risk (see [throttle-num-proxies.md](throttle-num-proxies.md)).
Switch hasher first:

```
uv add argon2-cffi
# then Argon2PasswordHasher first in PASSWORD_HASHERS
```
