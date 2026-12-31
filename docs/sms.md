# Connect an SMS provider

Leave `SMS_BACKEND` empty to use email without an SMS account. To enable SMS, add a synchronous Python function to your project, set its dotted import path in `.env`, and restart Django. Existing deployments need to configure this function even if they already have provider credentials.

```dotenv
SMS_BACKEND=integrations.sms.send_sms
```

For this example, create `integrations/__init__.py` and put the function in `integrations/sms.py`. Replace the client import and delivery call with your provider's SDK or HTTP client.

```python
from .client import client


def send_sms(*, phone: str, event: str, variables: dict[str, str]) -> bool:
    if event == "otp":
        text = f"Your verification code is {variables['code']}"
    elif event == "identifier_changed":
        text = f"Your {variables['identifier_type']} changed to {variables['new_identifier']}"
    else:
        return False

    result = client.send(to=phone, text=text, timeout=5)
    return result.accepted is True
```

The starter passes Iranian phone numbers in `+98` format. For template-based APIs, map each event to a template and pass the variables as parameters. Keep credentials in environment variables and load them in `config/constants.py`. Keep codes, identifiers, and credentials out of logs.

- `otp` covers login and password changes. Keep `code` as a string to preserve leading zeros. Return `True` only when the provider accepts the message. Any other result or exception returns HTTP 503 without caching the code.
- `identifier_changed` sends a notification to the previous phone when it changes or when adding the first email to a phone account. The `identifier_type` is `email` or `phone`. A failed notification leaves the saved change intact.

Run `uv run python -m pytest users/tests/test_sms.py` to exercise the integration with a fake backend.
