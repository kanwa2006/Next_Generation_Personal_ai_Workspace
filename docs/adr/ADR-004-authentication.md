# ADR-004 — In-memory access token + rotating HttpOnly refresh cookie

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** System Architect (Gate S)

## Context
The brief specified "JWT, refresh tokens, secure password hashing, HTTP-only cookies where appropriate." The phrase
*where appropriate* is ambiguous, and the common reading — access token in `localStorage` — is exfiltratable by any
XSS.

## Decision

| Element | Choice |
|---|---|
| Password hashing | **Argon2id** via `argon2-cffi` |
| Access token | JWT HS256, **10 min**, held in a module-scoped variable in `lib/auth.ts` — never `localStorage`, never `sessionStorage`, never a serialisable store |
| Refresh token | 7 days, `HttpOnly; Secure; SameSite=Lax; Path=/api/v1/auth` |
| Rotation | New refresh token issued on every use; predecessor marked used |
| Reuse detection | Presenting an already-used token revokes the **entire token family** |
| Storage | Only a SHA-256 hash of the refresh token is stored |
| Transport | `Authorization: Bearer` header. **No token in any URL, including SSE.** |
| Secret | `PRAXIS_JWT_SECRET`, ≥ 32 bytes; the app refuses to start if unset or default |

Losing the access token on page refresh is intentional; a silent refresh at app boot restores the session.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Access token in `localStorage` | Any XSS exfiltrates a long-lived credential. The convenience is not worth it. |
| Both tokens in cookies | Requires CSRF tokens on every mutating request — more moving parts and more ways to get it wrong under time pressure. |
| Session cookies, no JWT | Simpler, but the SSE endpoint and future API clients benefit from a bearer token, and stateless verification keeps request latency flat. |
| bcrypt / PBKDF2 | Argon2id is the current recommendation and is memory-hard. `argon2-cffi` is a one-line dependency. |
| `passlib` | Semi-unmaintained. Using `argon2-cffi` directly removes a layer and a risk. |
| No refresh rotation | A stolen refresh token would be valid for seven days with no detection. |
| Long-lived access tokens, no refresh | Simplest, and the worst possible option for a product whose thesis is trust. |

## Trade-offs
- **Gain:** XSS cannot read either token. Theft of a refresh token is self-limiting — the first reuse kills the family.
- **Gain:** cookie `Path` is scoped to `/api/v1/auth`, so the cookie is never attached to any other endpoint. That
  narrow scope is what makes `SameSite=Lax` sufficient without separate CSRF tokens.
- **Cost:** one extra request at app boot. ~60 lines of backend. Both trivially worth it.
- **Cost:** a refresh interceptor with single-flight de-duplication is needed on the client to avoid a refresh storm.

## Consequences
- The client attempts **exactly one** refresh on a 401, then signs out. Never loops.
- Login and register return identical messages and comparable timing for unknown email and wrong password — no user
  enumeration.
- Rate limits: register 5/15min/IP, login 10/15min/IP, refresh 60/hour/user.
- Cross-user access returns **404, not 403** — a 403 confirms the resource exists.
- Gate S runs during P2, when auth is written. Auth is never retrofitted.

## Future
Adding OAuth sign-in slots in beside password auth without changing token handling — the session model is
independent of the authentication method.
