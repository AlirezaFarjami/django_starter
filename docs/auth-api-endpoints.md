# Auth API Endpoints

**Version:** v1  
**Base URL:** `/api/v1/auth/`

---

## Table of Contents

1. [Overview](#overview)
2. [Authentication & Cookies](#authentication--cookies)
3. [Auth Flows](#auth-flows)
4. [Endpoints](#endpoints)
5. [Cookie Reference](#cookie-reference)
6. [Identifier Format](#identifier-format)

---

## Overview

The Auth API provides login, registration, password management, and account endpoints. All authentication is **cookie-based**: access and refresh tokens are set in HTTP-only cookies and sent automatically by the browser.

### Login Methods

- **Identifier + OTP** — Send OTP to email or phone, verify, then login (auto-creates user if new)
- **Identifier + Password** — Login with email/phone and password (for users who have set a password)
- **Google** — Login with Google ID token

---

## Authentication & Cookies

### How It Works

- Protected endpoints read the **access token** from the `access_token` cookie.
- The backend also accepts `Authorization: JWT <access_token>` for non-browser clients.
- No need to send tokens manually when using cookies — the browser sends them with `credentials: 'include'` (or equivalent).

### CORS

- Use `credentials: 'include'` (or `withCredentials: true`) on fetch/XHR so cookies are sent cross-origin.
- The API must have `CORS_ALLOW_CREDENTIALS = True` and appropriate `CORS_ALLOWED_ORIGINS`.

---

## Auth Flows

### 1. OTP Login / Registration

```
1. POST /api/v1/auth/otp/send/     { "identifier": "email@example.com" | "+989123456789" }
2. User receives a six-digit OTP via email or SMS (local email appears in the server terminal)
3. POST /api/v1/auth/otp/verify/   { "identifier": "...", "otp": "123456" }
4. If new user → account is created automatically
5. Response sets access_token + refresh_token cookies
```

### 2. Password Login

```
1. POST /api/v1/auth/login/        { "identifier": "email@example.com", "password": "..." }
2. Response sets access_token + refresh_token cookies
```

### 3. Google Login

```
1. Obtain Google ID token from client SDK
2. POST /api/v1/auth/google/  { "id_token": "..." }
3. Response sets access_token + refresh_token cookies
   (Creates or links user based on google_id / email)
```

### 4. Password Change (OTP-gated, unified set/forgot)

```
1. POST /api/v1/auth/password-change/request-otp/  { "channel": "email" | "phone" }
2. User receives OTP
3. POST /api/v1/auth/password-change/verify-otp/   { "otp": "123456" }
4. Response sets forgot_password_token cookie
5. POST /api/v1/auth/password-change/complete/     { "new_password": "..." }
6. Password updated, cookies refreshed
```

### 5. Password Change (old password only)

```
1. POST /api/v1/auth/password-change/with-old-password/
   { "old_password": "...", "new_password": "..." }
2. Password updated, cookies refreshed
```

---

## Endpoints

### Login & Registration

#### Send OTP

If SMS is disabled or the backend fails, phone OTP requests return `503` with `{"detail":"SMS send failed"}`. This also applies to password-change OTP requests. See [SMS setup](sms.md).

**Endpoint:** `POST /api/v1/auth/otp/send/`  
**Auth:** None  
**Throttle:** 60/min per IP, plus a global daily SMS cap (`otp_global`). One identifier gets at most one code per 2 min — a resend while a code is still live returns 400. Refuses while the identifier is locked out.

**Request:**
```json
{
  "identifier": "user@example.com"
}
```
or
```json
{
  "identifier": "+989123456789"
}
```

**Response:** `200 OK`
```json
{
  "message": "OTP sent"
}
```

---

#### Verify OTP (Login/Register)

**Endpoint:** `POST /api/v1/auth/otp/verify/`  
**Auth:** None  
For anonymous callers the limit is 120 requests per minute per IP. Five wrong codes in a row lock the identifier for 10 minutes.

**Request:**
```json
{
  "identifier": "user@example.com",
  "otp": "123456"
}
```

**Response:** `200 OK`
```json
{
  "message": "Login successful"
}
```
Sets `access_token` and `refresh_token` cookies. Creates a new user if none exists for the identifier.

---

#### Password Login

**Endpoint:** `POST /api/v1/auth/login/`  
**Auth:** None  
For anonymous callers the limit is 120 requests per minute per IP. Five wrong passwords in a row lock the identifier for 10 minutes.

**Request:**
```json
{
  "identifier": "user@example.com",
  "password": "securepass123"
}
```

**Response:** `200 OK`
```json
{
  "message": "Login successful"
}
```
Sets `access_token` and `refresh_token` cookies.

**Errors:** `400 Bad Request` — `"Invalid credentials"`; `429 Too Many Requests` — throttled or locked

---

#### Google Login

**Endpoint:** `POST /api/v1/auth/google/`  
**Auth:** None  
For anonymous callers the limit is 120 requests per minute per IP.

**Request:**
```json
{
  "id_token": "<google_id_token_from_client_sdk>"
}
```

**Response:** `200 OK`
```json
{
  "message": "Login successful"
}
```
Sets `access_token` and `refresh_token` cookies. Creates or links user by `google_id` / verified email.

---

### Session

#### Logout

**Endpoint:** `POST /api/v1/auth/logout/`  
**Auth:** None (clears cookies even if unauthenticated)

**Response:** `200 OK`
```json
{
  "message": "Logged out successfully"
}
```
Clears `access_token`, `refresh_token`, and `forgot_password_token` cookies.

---

#### Refresh Token

**Endpoint:** `POST /api/v1/auth/refresh/`  
**Auth:** None

The refresh token is read from the `refresh_token` HTTP-only cookie (sent automatically by the browser with `credentials: 'include'`). For non-browser clients, the refresh token can optionally be sent in the request body as `{"refresh": "<refresh_token>"}`.

**Request (cookie-based):**  
No body required. The backend reads the `refresh_token` cookie.

**Request (body fallback for API clients):**
```json
{
  "refresh": "<refresh_token>"
}
```

**Response:** `200 OK`
```json
{
  "message": "Token refreshed"
}
```
Sets the new `access_token` in an HTTP-only cookie (and, if refresh rotation is enabled, updates the `refresh_token` cookie). Tokens are not returned in the response body.

**Errors:** `401 Unauthorized` — Missing refresh token, or token invalid/expired (e.g. `{"detail": "Refresh token required."}` or `{"detail": "Token is invalid or expired"}`).

---

#### Me (Current User)

**Endpoint:** `GET /api/v1/auth/me/`  
**Auth:** Required (cookie or `Authorization: JWT <access_token>`)

**Response:** `200 OK`
```json
{
  "id": "01937d3f-8a2b-7c41-9f00-2b1c8e5a4d10",
  "username": "01937d3f-8a2b-7c41-9f00-2b1c8e5a4d10",
  "email": "user@example.com",
  "phone": null
}
```

---

#### Change Username

Send `PATCH /api/v1/auth/me/` while logged in. The response contains the updated profile in the same format as `GET /api/v1/auth/me/`. Email and phone changes go through [Upsert Identifier](#upsert-identifier).

```json
{"username": "demo"}
```

---

### Password Management

#### Password Change — Request OTP

**Endpoint:** `POST /api/v1/auth/password-change/request-otp/`  
**Auth:** Required  
**Throttle:** Same as OTP send

**Request:**
```json
{
  "channel": "email"
}
```
or `"channel": "phone"`

**Response:** `200 OK`
```json
{
  "message": "OTP sent"
}
```
OTP is sent to the user's email or phone. User must have that channel set.

**Errors:** `400 Bad Request` — `"User has no email set."` or `"User has no phone set."`

---

#### Password Change — Verify OTP

**Endpoint:** `POST /api/v1/auth/password-change/verify-otp/`  
**Auth:** Required

**Request:**
```json
{
  "otp": "123456"
}
```

**Response:** `200 OK`
```json
{
  "message": "OTP verified. You can now complete password change."
}
```
Sets `forgot_password_token` cookie (short-lived, used only for the complete step).

**Errors:** `400 Bad Request` — `"OTP request expired or not found. Please request a new OTP."`

---

#### Password Change — Complete

**Endpoint:** `POST /api/v1/auth/password-change/complete/`  
**Auth:** Required + valid `forgot_password_token` cookie (from verify-otp step)

**Request:**
```json
{
  "new_password": "NewSecurePass123!"
}
```
Password must pass Django validators (length, complexity, etc.).

**Response:** `200 OK`
```json
{
  "message": "Password changed successfully"
}
```
Updates password, clears `forgot_password_token`, refreshes `access_token` and `refresh_token`.

**Errors:** `403 Forbidden` — Missing or invalid `forgot_password_token` cookie.

---

#### Password Change — With Old Password

**Endpoint:** `POST /api/v1/auth/password-change/with-old-password/`  
**Auth:** Required

**Request:**
```json
{
  "old_password": "CurrentPass123!",
  "new_password": "NewSecurePass123!"
}
```

**Response:** `200 OK`
```json
{
  "message": "Password changed successfully"
}
```

**Errors:** `400 Bad Request` — `"Old password is incorrect"` (on `old_password` field).

---

### Account Management

#### Upsert Identifier

**Endpoint:** `POST /api/v1/auth/upsert-identifier/`  
**Auth:** Required

First request a code for the new email or phone through `POST /api/v1/auth/otp/send/`. Submit the same identifier and its code here to update the account.

**Request:**
```json
{
  "identifier": "newemail@example.com",
  "otp": "123456"
}
```

**Response:** `200 OK`
```json
{
  "id": "01937d3f-8a2b-7c41-9f00-2b1c8e5a4d10",
  "username": "demo",
  "email": "newemail@example.com",
  "phone": "+989123456789"
}
```

---

## Cookie Reference

| Cookie Name             | Purpose                                   | Set By                          | TTL / Clearing              |
|-------------------------|-------------------------------------------|---------------------------------|-----------------------------|
| `access_token`          | JWT for API auth                          | Login, refresh, password-change | 1 day                       |
| `refresh_token`         | JWT for obtaining new access tokens       | Login, refresh, password-change | 1 year                      |
| `forgot_password_token` | Temp token for OTP-gated password change  | password-change/verify-otp      | ~10 min; cleared on complete |

All cookies are:
- **HTTP-only** (not accessible via JavaScript)
- **SameSite=Lax**
- **Secure** in production (`DEBUG=False`)

Logout clears all three cookies.

---

## Identifier Format

- **Email:** Valid email format (e.g. `user@example.com`)
- **Phone:** Iranian format `+98` + 10 digits (e.g. `+989123456789`)
