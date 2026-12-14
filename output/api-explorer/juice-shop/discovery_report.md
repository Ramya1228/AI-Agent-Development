# API Discovery Report - juice-shop
Generated 2026-12-14 · Source https://github.com/juice-shop/juice-shop.git (commit 9fdb1f8f09d13bf12b18219ace3d8f7c3d77222f) · Scope `.` · Depth 3 · Contract v2.0.0

## Overview
- Language / framework: TypeScript, Express ^4.22.1 (finale-rest generates the `/api/<Model>s` CRUD resources, socket.io for WebSocket).
- Files scanned: 115 (routes, lib, models, server.ts, app.ts).
- Endpoints: 155 (154 HTTP, 1 WebSocket). By method: GET 78, POST 39, PUT 21, PATCH 1, DELETE 15, WS 1.
- Confidence: 43 high, 112 medium, 0 low. Schemas: 44, fields: 140, fields with constraints or enum: 6.
- Duplicates removed: 2 (`GET /metrics` registered twice, `POST /rest/user/data-export` has two chained handlers). Unresolved references: 2.

## Authentication
| Scheme | Type | Credential | How to obtain |
|---|---|---|---|
| BearerJWT | http bearer (JWT, RS256, 6h) | `Authorization: Bearer {{token}}` | `POST /rest/user/login`, field `authentication.token` (also 2FA verify, passkey login-verify, deluxe upgrade) |
| TokenCookie | apiKey, cookie `token` | same JWT in cookie | same login response (server also sets the cookie once a bearer token is seen) |
| TotpTmpToken | custom, body `tmpToken` | temporary JWT | `POST /rest/user/login` 401 body `data.tmpToken` (users with 2FA) |
| PasskeyCeremonyToken | custom, body `authToken` | ceremony token | `POST /rest/passkey/login-options`, field `authToken` |

Required: 90 endpoints. Public: 65 endpoints (no auth layer found in global, router or endpoint layers; passkey login-options is explicitly public). Unknown: 0.
Guards seen: `isAuthorized` (express-jwt, public key), `appendUserId` (token must be in the in-memory token map, else 401), `isAccounting` (role `accounting`, else 403), `denyAll` (always 401), plus in-handler checks of the token map (errors surface as 500 through errorhandler).

## Authorization
25 endpoints carry role or ownership rules: accounting-only (`/rest/order-history/orders`, `/rest/order-history/:id/delivery-status`, `/api/Quantitys/:id` GET and PUT with an additional IP filter), customer-only deluxe flows, owner-scoped Address and Card handlers (400 when the id is not the caller's), basket-item stock limits, and `denyAll` blocks on many finale routes (success responses are unreachable and marked so in `execution_metadata.notes`).

## Endpoint catalogue
The full catalogue (ID, method, path, auth, request, responses, DB operations, source file:line, confidence) is in `api_repository.json#/endpoints`. Groups:
- finale CRUD, 14 models, 70 routes (`/api/Users`, `/api/Products`, `/api/Feedbacks`, `/api/BasketItems`, `/api/Challenges`, `/api/Complaints`, `/api/Recycles`, `/api/SecurityQuestions`, `/api/SecurityAnswers`, `/api/Addresss`, `/api/PrivacyRequests`, `/api/Cards`, `/api/Quantitys`, `/api/Hints`) plus `/api/Deliverys` (2).
- `/rest/*` custom endpoints (user, 2fa, passkey, basket, orders, wallet, deluxe, reviews, captcha, web3, chat, admin, continue-code), `/b2b/v2/orders`, `/profile*`, `/dataerasure`, `/snippets*`, file servers (`/ftp/:file`, `/ftp/quarantine/:file`, `/encryptionkeys/:file`, `/support/logs/:file`), static/hidden pages, `/metrics`, `/redirect`, video routes, `WS /socket.io/`.

## Database operations
Persistence is Sequelize (SQLite) for relational entities and an in-memory MongoDB-compatible collection for orders and reviews. 80 endpoints have recorded DB operations. Per entity: User (query 3, create 1, read 4, update 9), Product (query 3, create 1, read 1, update 1), Address (1 of each), Card (query, create, read, delete), BasketItem (query 1, create 1, read 2, update 1, delete 1), Feedback (query, create, read, delete), Basket (read 2, update 1, upsert 1), Order (query 3, update 1), Review (update 2, query 1, create 1), Passkey (query, delete, read, create), Wallet (create, read, update), plus single operations on Captcha, ImageCaptcha, Challenge, Complaint, Delivery, Hint, Memory, PrivacyRequest (create 2), Quantity, Recycle, SecurityAnswer, SecurityQuestion.

## Dependencies and flows
- Edges: 139 (111 confirmed, 28 inferred). Resource flows: Address, Basket, BasketItem, Card, Feedback, Order, Passkey, Product, Review, User, Wallet and others (34 resources).
- Main chains: register (`POST /api/Users`) -> login (`POST /rest/user/login`, yields token and basket id) -> add basket item -> apply coupon -> checkout; create Address/Card -> checkout/wallet/deluxe; captcha -> `POST /api/Feedbacks`; 2FA status -> setup; login -> 2FA verify.
- Cleanup: 14 endpoints leave data behind; delete endpoints exist only for Feedback, BasketItem, Address, Card, Passkey. Users, Products, Complaints, Recycles, SecurityAnswers, PrivacyRequests, Memories and Reviews cannot be removed through the API.
- External test data (17 requirements): existing user credentials, accounting-role credentials, registered email with security answer, coupon code, TOTP code, WebAuthn attestation/assertion, image-captcha solution, wallet address, image URL; synthetic: new user email/password, card details, upload files.

## Extraction coverage
- Request bodies: 57 of 61 body methods resolved with fields or schemas (4 have no body in code); resolved 100%.
- Success schemas: 107 of 154 HTTP endpoints (the rest are files, HTML, redirects, streams or unmodelled shapes).
- metadata_status: request confirmed 122, partial 20, inferred 13; response confirmed 52, partial 41, inferred 61, unknown 1; authentication confirmed 155; authorization confirmed 144, partial 11; dependencies confirmed 134, inferred 18, partial 3.

## Comparison
Not run (no spec supplied). `swagger.yml` in the repo (B2B v2, one path) was not used as evidence.

## Duplicates, unresolved references, limitations
- Duplicates: `GET /metrics` (server.ts:714 kept, :769 duplicate); `POST /rest/user/data-export` (two chained handlers, one endpoint).
- Unresolved: finale-rest endpoints are generated at runtime (package not in the repo), so the verbs are finale defaults and `PATCH` on update may also exist; the Angular catch-all `app.use(serveAngularClient())` is not recorded.
- Not recorded as endpoints: static mounts, directory listings (`/ftp`, `/encryptionkeys`, `/support/logs`, `/infrastructure`, `/.well-known`), `/api-docs` (swagger-ui), robots.txt, CORS pre-flight `OPTIONS *`.
- File-serving `app.use` mounts match all methods; recorded as GET. `/ftp/:file` is declared with a regex lookahead; recorded as `/ftp/:file`.
- Errors passed with `next(new Error())` end in errorhandler and are recorded as 500 (inferred) unless a status was set first.
- Session state (tokens) lives in server memory; a restart invalidates tokens.
- Finale response shapes (`{status:'success', data}`) and status codes (201 on create, 200 otherwise) rest on library defaults plus the server.ts hook; marked `inferred`.
- Skipped sensitive files: `ctf.key`, `encryptionkeys/` contents (not opened).

## Output files
- `api_repository.json` (primary, includes models)
- `endpoint_dependencies.json`
- `discovery_report.md`
