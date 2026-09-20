# Per-IP throttles are bypassable

`NUM_PROXIES` unset → DRF `get_ident()` returns the whole `X-Forwarded-For`
header, which the client controls:

```python
return "".join(xff.split()) if xff else remote_addr
```

Fresh XFF value per request = fresh throttle bucket. Defeats `otp_send`,
`otp_verify`, `login`, and the `anon`/`user` caps alike.

Prod sits behind a proxy (`SECURE_PROXY_SSL_HEADER` is set) but the count was
never declared.

## Fix

`config/settings/prod.py`, in `REST_FRAMEWORK`:

```python
"NUM_PROXIES": 1,  # = number of proxies you control
```

Then `get_ident` takes `addrs[-1]` — appended by the proxy, unforgeable.

## Also

- `client_ip()` in `users/services/security_service.py` takes the *first* XFF
  hop → spoofable, so `SecurityAlert.ip_address` is currently attacker-typed.
  With the proxy count known, take the correct hop instead.
- `OTPDailyPerIPThrottle` (60/day) is gone — an invented number that NATed
  carrier IPs tripped before any attacker did. `otp_global` is now the only
  spend ceiling, so it needs an alert on consumption rather than a silent 429
  once the day's budget is spent.
- The remaining per-IP rates were raised to levels no honest carrier NAT can
  reach. They bound volume only; nothing about an account's safety rests on
  them. Restoring a meaningful per-caller OTP cap means keying on the
  identifier, not the IP — worth doing once `NUM_PROXIES` is set.
