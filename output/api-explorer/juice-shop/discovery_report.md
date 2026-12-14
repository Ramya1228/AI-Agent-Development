# API Discovery Report: juice-shop
Generated 2026-12-14 · Source https://github.com/juice-shop/juice-shop.git (commit 9fdb1f8f09d13bf12b18219ace3d8f7c3d77222f) · Scope . · Depth 3 · Contract v2.0.0

## Overview
- Language / framework: TypeScript, Express (^4.22.1) with finale-rest generating resource routes; single application, all routes registered in `configureApp` (server.ts:171-721).
- Files scanned: 219. Endpoints: 150 (150 HTTP, 0 WebSocket). By method: GET 74, POST 39, PUT 21, PATCH 1, DELETE 15.
- Schemas: 14 models (83 fields, 8 with constraints or enum). No spec was supplied, so no comparison was run.

## Authentication
| Scheme | Type | Credential | How to obtain |
|---|---|---|---|
| BearerJWT | http bearer (RS256 JWT, 6h) | `Authorization: Bearer <token>` | POST /rest/user/login, field `authentication.token` (also issued by 2FA verify, passkey login-verify, deluxe upgrade) |
| TokenCookie | session cookie `token` | same JWT in cookie | same login token (relation inferred) |
| TmpToken | custom, body field `tmpToken` | 2FA second step | 401 response of login, `data.tmpToken` |
| SecurityAnswer | custom, body field `answer` | password reset | supplied externally |

Counts: auth required 90, public 60, unknown 0. Public endpoints are marked `no_auth_in_any_layer` (global, router and endpoint layers checked) or `explicit` (comment or exemption in code). Note that `isAuthorized` only verifies the JWT; `denyAll` guards use a random secret and always reject.

## Authorization
46 endpoints carry authorization rules. Accounting role: GET/PUT /api/Quantitys/:id (plus an IP filter with a malformed allow-list entry), GET /rest/order-history/orders, PUT /rest/order-history/:id/delivery-status. Ownership filtering by token user id: /api/Addresss, /api/Cards, wallet, deluxe. Most other authenticated endpoints have no ownership check (marked partial).

## Endpoint catalogue
The full catalogue (id, method, path, auth, request, success, errors, DB ops, source, confidence) is in `api_repository.json#/endpoints`. Groups:
- finale resources `/api/<Model>s` and `/api/<Model>s/:id` for User, Product, Feedback, BasketItem, Challenge, Complaint, Recycle, SecurityQuestion, SecurityAnswer, Address, PrivacyRequest, Card, Quantity, Hint (70 endpoints; many are blocked by `denyAll`).
- custom `/rest/*` handlers (user, basket, products, orders, wallet, deluxe, memories, reviews, 2FA, passkey, web3, chat, continue codes).
- `/b2b/v2/orders`, uploads (`/file-upload`, `/profile/image/*`, `/rest/memories`), profile and data-erasure pages, snippets, file servers (`/ftp/:file`, `/ftp/quarantine/:file`, `/encryptionkeys/:file`, `/support/logs/:file`), `/metrics`, `/redirect`, easter eggs.

## Database operations
Entities with operations (from stats): Address, Basket, BasketItem, Captcha, Card, Challenge, Complaint, Feedback, Hint, Memory, Order (MongoDB), Passkey, PrivacyRequestModel, Product, Quantity, Recycle, Review (MongoDB), SecurityAnswer, SecurityQuestion, User, Wallet. 57 endpoints record at least one database operation. Finale operations are relation `inferred`.

## Dependencies and flows
- 126 dependency edges: 109 confirmed, 17 inferred. Resource flows: 27 resources (e.g. User, Product, Feedback, BasketItem, Address, Card).
- Main chains: POST /rest/user/login (token and basket id) feeds nearly every authenticated call; GET /rest/captcha feeds POST /api/Feedbacks; POST /api/Addresss and POST /api/Cards feed their `:id` reads and deletes and wallet top-up; continue-code GETs feed the matching apply PUTs.
- Cleanup required for 15 endpoints; many creates have no deleting endpoint (users, products, complaints, recycles, privacy requests, security answers, orders, memories, reviews).
- External test data needed: accounting_credentials, coupon_code, existing_user_email, image_url, security_answer, totp_code, user_credentials, webauthn_assertion, webauthn_attestation.

## Extraction coverage
| Section | confirmed | partial | unknown / inferred |
|---|---|---|---|
| request | 103 | 47 | 0 |
| response | 42 | 74 | 34 unknown |
| authentication | 147 | 3 | 0 |
| authorization | 136 | 14 | 0 |
| dependencies | 135 | 2 | 13 inferred |

Confidence: high 18, medium 130, low 2 (POST /rest/chat, POST /dataerasure). Request bodies resolved 100%; 75 endpoints have a success schema. Unknown responses are mostly denyAll-blocked endpoints.

## Comparison
Not run (no spec supplied).

## Duplicates, unresolved references, limitations
- duplicates[]: 12 entries, all "identical discovery merged". They are artifacts of correction part files, not real duplicate routes.
- Unresolved (4): finale library internals (methods incl. possible PATCH, status codes), socket.io events, security.txt middleware, static/Swagger/Angular mounts.
- Limitations: finale-generated endpoints are medium confidence; app.use file mounts accept all methods but only GET is recorded; some custom handler bodies (chat, dataErasure POST, checkout) only partly traced; `next(err)` statuses come from errorhandler and are not recorded; test, frontend and infrastructure code excluded; `ctf.key` and `encryptionkeys/` not opened.

## Output files
- `api_repository.json` (primary, includes the models)
- `endpoint_dependencies.json`
- `discovery_report.md`
