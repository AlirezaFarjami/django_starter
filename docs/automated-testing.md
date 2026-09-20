Absolutely — here’s the updated, clean, and ready-to-commit version of your internal doc reflecting the refined and more natural naming rules (no status codes after `then` unless the status itself is the focus):

---

# 🧪 Test Function Naming Conventions

This document defines the **naming convention for test functions** used across the project to keep our test suite clear, consistent, and easy to navigate.

---

## ✅ General Rules

* All test functions **must start with `test_`**.
* Use **snake_case** and keep names **descriptive, not abbreviated**.
* Use **double underscores (`__`)** to separate logical parts of the test name.
* Each test should cover **one clear behavior or outcome**.
* Test names should read **like short English sentences**.

---

## 🧱 Default Pattern — Subject–When–Then

**Format:**

```
test_<subject_or_action>__when_<context>__then_<expected_behavior>()
```

**Purpose:**
Readable, self-descriptive naming for business logic, validations, and behavioral tests.

**Examples:**

```python
test_verify__when_registered_user_and_correct_otp__then_returns_tokens()
test_verify__when_new_user_and_correct_otp__then_returns_temp_token()
test_send__when_invalid_identifier__then_returns_validation_error()
test_verify__when_wrong_otp__then_returns_unauthorized()
```

Use this format for **most tests** (unit and functional).

---

## 🌐 Optional Pattern — HTTP-Centric

**Format:**

```
test_<httpverb>_<endpoint_or_subject>__when_<context>__then_<expected_behavior>()
```

**Purpose:**
For endpoint-level or integration tests where the **HTTP request and route** are the focus.

**Examples:**

```python
test_post_send__when_valid_identifier__then_sends_otp_successfully()
test_post_verify__when_registered_user__then_returns_jwt_tokens()
test_post_send__when_invalid_identifier__then_returns_validation_error()
```

> ⚠️ **Do not include numeric status codes (e.g., 200, 400)** in test names unless
> the status itself is the subject of the test (e.g., rate limiting, auth failures).

**Valid exception examples:**

```python
test_post_verify__when_rate_limited__then_429_too_many_requests()
test_post_verify__when_missing_token__then_401_unauthorized()
```

---

## 🧩 Additional Notes

* Use `pytest.mark.parametrize` with `ids=` for readable test reports:

  ```python
  @pytest.mark.parametrize("identifier", ["email", "phone"], ids=["email","phone"])
  def test_send__when_valid_identifier__then_sends_otp_successfully(...):
      ...
  ```
* Avoid vague names like `test_verify_success()` or `test_send_fails()`.
* Keep helper functions private (prefix with `_`) if not actual tests.
* Use clear subjects (`verify`, `send`, `login`, `create_user`, etc.) and real behaviors (`returns_tokens`, `raises_validation_error`, `creates_object`).

---

## 🧭 Summary

| Type                           | Pattern                                                              | Example                                                                |
| ------------------------------ | -------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| **Default (logic & behavior)** | `test_<subject>__when_<context>__then_<expected_behavior>()`         | `test_verify__when_wrong_otp__then_returns_unauthorized()`             |
| **HTTP / endpoint tests**      | `test_<verb>_<endpoint>__when_<context>__then_<expected_behavior>()` | `test_post_send__when_valid_identifier__then_sends_otp_successfully()` |

> **Guiding principle:**
> Keep names readable, behavior-oriented, and consistent — focus on *what happens*, not *which status code was returned*.

---

