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
155 endpoints, sorted by ID.

| ID | Method | Path | Auth | Request | Success | Errors | DB ops | Source (file:line) | Conf. |
|---|---|---|---|---|---|---|---|---|---|
| EP001 | GET | /.well-known/passkey-endpoints | public | - | 200 | - | - | routes/passkey.ts:276 | high |
| EP002 | GET | /.well-known/security.txt | public | - | 200 | - | - | routes/verify.ts:64 | medium |
| EP003 | GET | /api/Addresss | BearerJWT | - | 200 | 401 | query Address | routes/address.ts:9 | high |
| EP004 | POST | /api/Addresss | BearerJWT | body:Address | 201 | 401 | create Address | server.ts:537 | medium |
| EP005 | GET | /api/Addresss/:id | BearerJWT | path:1 | 200 | 400, 401 | read Address | routes/address.ts:16 | high |
| EP006 | PUT | /api/Addresss/:id | BearerJWT | path:1, body:Address | 200 | 401 | update Address | server.ts:537 | medium |
| EP007 | DELETE | /api/Addresss/:id | BearerJWT | path:1 | 200 | 400, 401 | delete Address | routes/address.ts:27 | high |
| EP008 | GET | /api/BasketItems | BearerJWT | - | 200 | 401 | query BasketItem | server.ts:537 | medium |
| EP009 | POST | /api/BasketItems | BearerJWT | body:BasketItem | 200 | 400, 401 | create BasketItem | routes/basketItems.ts:19 | medium |
| EP010 | GET | /api/BasketItems/:id | BearerJWT | path:1 | 200 | 401 | read BasketItem | server.ts:537 | medium |
| EP011 | PUT | /api/BasketItems/:id | BearerJWT | path:1, body:BasketItem | 200 | 400, 401 | read BasketItem, update BasketItem | server.ts:537 | medium |
| EP012 | DELETE | /api/BasketItems/:id | BearerJWT | path:1 | 200 | 401 | delete BasketItem | server.ts:537 | medium |
| EP013 | GET | /api/Cards | BearerJWT | - | 200 | 401 | query Card | routes/payment.ts:18 | high |
| EP014 | POST | /api/Cards | BearerJWT | body:Card | 201 | 401 | create Card | server.ts:537 | medium |
| EP015 | GET | /api/Cards/:id | BearerJWT | path:1 | 200 | 400, 401 | read Card | routes/payment.ts:39 | high |
| EP016 | PUT | /api/Cards/:id | BearerJWT | path:1, body:Card | 200 | 401 | - | server.ts:537 | medium |
| EP017 | DELETE | /api/Cards/:id | BearerJWT | path:1 | 200 | 400, 401 | delete Card | routes/payment.ts:68 | high |
| EP018 | GET | /api/Challenges | public | - | 200 | - | query Challenge | server.ts:537 | medium |
| EP019 | POST | /api/Challenges | BearerJWT | body:Challenge | 201 | 401 | - | server.ts:537 | medium |
| EP020 | GET | /api/Challenges/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP021 | PUT | /api/Challenges/:id | BearerJWT | path:1, body:Challenge | 200 | 401 | - | server.ts:537 | medium |
| EP022 | DELETE | /api/Challenges/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP023 | GET | /api/Complaints | BearerJWT | - | 200 | 401 | query Complaint | server.ts:537 | medium |
| EP024 | POST | /api/Complaints | BearerJWT | body:Complaint | 201 | 401 | create Complaint | server.ts:537 | medium |
| EP025 | GET | /api/Complaints/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP026 | PUT | /api/Complaints/:id | BearerJWT | path:1, body:Complaint | 200 | 401 | - | server.ts:537 | medium |
| EP027 | DELETE | /api/Complaints/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP028 | GET | /api/Deliverys | public | - | 200 | 400 | query Delivery | routes/delivery.ts:11 | medium |
| EP029 | GET | /api/Deliverys/:id | public | path:1 | 200 | 400 | read Delivery | routes/delivery.ts:32 | medium |
| EP030 | GET | /api/Feedbacks | public | - | 200 | - | query Feedback | server.ts:537 | medium |
| EP031 | POST | /api/Feedbacks | public | body:Feedback | 201 | 401 | create Feedback, read Captcha | server.ts:537 | medium |
| EP032 | GET | /api/Feedbacks/:id | BearerJWT | path:1 | 200 | 401 | read Feedback | server.ts:537 | medium |
| EP033 | PUT | /api/Feedbacks/:id | BearerJWT | path:1, body:Feedback | 200 | 401 | - | server.ts:537 | medium |
| EP034 | DELETE | /api/Feedbacks/:id | BearerJWT | path:1 | 200 | 401 | delete Feedback | server.ts:537 | medium |
| EP035 | GET | /api/Hints | public | - | 200 | - | query Hint | server.ts:537 | medium |
| EP036 | POST | /api/Hints | BearerJWT | body:Hint | 201 | 401 | - | server.ts:537 | medium |
| EP037 | GET | /api/Hints/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP038 | PUT | /api/Hints/:id | public | path:1, body:Hint | 200 | - | update Hint | server.ts:537 | medium |
| EP039 | DELETE | /api/Hints/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP040 | GET | /api/PrivacyRequests | BearerJWT | - | 200 | 401 | - | server.ts:537 | medium |
| EP041 | POST | /api/PrivacyRequests | BearerJWT | body:PrivacyRequestModel | 201 | 401 | create PrivacyRequest | server.ts:537 | medium |
| EP042 | GET | /api/PrivacyRequests/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP043 | PUT | /api/PrivacyRequests/:id | BearerJWT | path:1, body:PrivacyRequestModel | 200 | 401 | - | server.ts:537 | medium |
| EP044 | DELETE | /api/PrivacyRequests/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP045 | GET | /api/Products | public | - | 200 | - | query Product | server.ts:537 | medium |
| EP046 | POST | /api/Products | BearerJWT | body:Product | 201 | 401 | create Product | server.ts:537 | medium |
| EP047 | GET | /api/Products/:id | public | path:1 | 200 | - | read Product | server.ts:537 | medium |
| EP048 | PUT | /api/Products/:id | public | path:1, body:Product | 200 | - | update Product | server.ts:537 | medium |
| EP049 | DELETE | /api/Products/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP050 | GET | /api/Quantitys | public | - | 200 | - | query Quantity | server.ts:537 | medium |
| EP051 | POST | /api/Quantitys | BearerJWT | body:Quantity | 201 | 401 | - | server.ts:537 | medium |
| EP052 | GET | /api/Quantitys/:id | BearerJWT | path:1 | 200 | 403 | read Quantity | server.ts:537 | medium |
| EP053 | PUT | /api/Quantitys/:id | BearerJWT | path:1, body:Quantity | 200 | 403 | update Quantity | server.ts:537 | medium |
| EP054 | DELETE | /api/Quantitys/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP055 | GET | /api/Recycles | public | - | 200 | - | - | routes/recycles.ts:23 | medium |
| EP056 | POST | /api/Recycles | BearerJWT | body:Recycle | 201 | 401 | create Recycle | server.ts:537 | medium |
| EP057 | GET | /api/Recycles/:id | public | path:1 | 200 | - | read Recycle | routes/recycles.ts:11 | medium |
| EP058 | PUT | /api/Recycles/:id | BearerJWT | path:1, body:Recycle | 200 | 401 | - | server.ts:537 | medium |
| EP059 | DELETE | /api/Recycles/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP060 | GET | /api/SecurityAnswers | BearerJWT | - | 200 | 401 | - | server.ts:537 | medium |
| EP061 | POST | /api/SecurityAnswers | public | body:SecurityAnswer | 201 | - | create SecurityAnswer | server.ts:537 | medium |
| EP062 | GET | /api/SecurityAnswers/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP063 | PUT | /api/SecurityAnswers/:id | BearerJWT | path:1, body:SecurityAnswer | 200 | 401 | - | server.ts:537 | medium |
| EP064 | DELETE | /api/SecurityAnswers/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP065 | GET | /api/SecurityQuestions | public | - | 200 | - | query SecurityQuestion | server.ts:537 | medium |
| EP066 | POST | /api/SecurityQuestions | BearerJWT | body:SecurityQuestion | 201 | 401 | - | server.ts:537 | medium |
| EP067 | GET | /api/SecurityQuestions/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP068 | PUT | /api/SecurityQuestions/:id | BearerJWT | path:1, body:SecurityQuestion | 200 | 401 | - | server.ts:537 | medium |
| EP069 | DELETE | /api/SecurityQuestions/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP070 | GET | /api/Users | BearerJWT | - | 200 | 401 | query User | server.ts:537 | medium |
| EP071 | POST | /api/Users | public | body:User | 201 | 400 | create User, create Wallet | server.ts:537 | medium |
| EP072 | GET | /api/Users/:id | BearerJWT | path:1 | 200 | 401 | read User | server.ts:537 | medium |
| EP073 | PUT | /api/Users/:id | BearerJWT | path:1, body:User | 200 | 401 | - | server.ts:537 | medium |
| EP074 | DELETE | /api/Users/:id | BearerJWT | path:1 | 200 | 401 | - | server.ts:537 | medium |
| EP075 | POST | /b2b/v2/orders | BearerJWT | body:inline | 200 | 503 | - | routes/b2bOrder.ts:16 | high |
| EP076 | GET | /dataerasure | TokenCookie | - | 200 | 500 | read User | routes/dataErasure.ts:22 | medium |
| EP077 | POST | /dataerasure | TokenCookie | body:inline | 200 | 500 | create PrivacyRequest | routes/dataErasure.ts:72 | medium |
| EP078 | GET | /encryptionkeys/:file | public | path:1 | 200 | 403 | - | routes/keyServer.ts:9 | medium |
| EP079 | POST | /file-upload | public | body:inline | 204 | 400, 410, 503 | - | routes/fileUpload.ts:39 | medium |
| EP080 | GET | /ftp/quarantine/:file | public | path:1 | 200 | 403 | - | routes/quarantineServer.ts:9 | medium |
| EP081 | GET | /ftp/:file | public | path:1 | 200 | 403 | - | routes/fileServer.ts:13 | medium |
| EP082 | GET | /metrics | public | - | 200 | - | - | routes/metrics.ts:84 | high |
| EP083 | GET | /profile | TokenCookie | - | 200 | 500 | read User | routes/userProfile.ts:24 | high |
| EP084 | POST | /profile | TokenCookie | body:inline | 302 | 500 | update User | routes/updateUserProfile.ts:15 | high |
| EP085 | POST | /profile/image/file | TokenCookie | body:inline | 302 | 415, 500 | update User | routes/profileImageFileUpload.ts:14 | medium |
| EP086 | POST | /profile/image/url | TokenCookie | body:inline | 302 | 500 | update User | routes/profileImageUrlUpload.ts:16 | medium |
| EP087 | GET | /promotion | public | - | 200 | - | - | routes/videoHandler.ts:50 | medium |
| EP088 | GET | /redirect | public | query:1 | 302 | 406 | - | routes/redirect.ts:12 | high |
| EP089 | POST | /rest/2fa/disable | BearerJWT | body:inline | 200 | 401 | update User | routes/2fa.ts:142 | medium |
| EP090 | POST | /rest/2fa/setup | BearerJWT | body:inline | 200 | 401 | update User | routes/2fa.ts:97 | medium |
| EP091 | GET | /rest/2fa/status | BearerJWT | - | 200 | 401 | - | routes/2fa.ts:58 | medium |
| EP092 | POST | /rest/2fa/verify | TotpTmpToken | body:inline | 200 | 401 | read User | routes/2fa.ts:16 | medium |
| EP093 | GET | /rest/admin/application-configuration | public | - | 200 | - | - | routes/appConfiguration.ts:9 | high |
| EP094 | GET | /rest/admin/application-version | public | - | 200 | - | - | routes/appVersion.ts:11 | high |
| EP095 | GET | /rest/basket/:id | BearerJWT | path:1 | 200 | 401 | read Basket | routes/basket.ts:15 | high |
| EP096 | POST | /rest/basket/:id/checkout | BearerJWT | path:1, body:inline | 200 | 500 | read Basket | routes/order.ts:32 | medium |
| EP097 | PUT | /rest/basket/:id/coupon/:coupon | BearerJWT | path:2 | 200 | 404, 500 | update Basket | routes/coupon.ts:10 | medium |
| EP098 | GET | /rest/captcha | public | - | 200 | - | create Captcha | routes/captcha.ts:9 | medium |
| EP099 | POST | /rest/chat | public | body:inline | 200 | - | query Product | routes/chat.ts:115 | medium |
| EP100 | GET | /rest/continue-code | public | - | 200 | - | - | routes/continueCode.ts:12 | high |
| EP101 | GET | /rest/continue-code-findIt | public | - | 200 | - | - | routes/continueCode.ts:24 | high |
| EP102 | PUT | /rest/continue-code-findIt/apply/:continueCode | public | path:1 | 200 | 404 | - | routes/restoreProgress.ts:40 | high |
| EP103 | GET | /rest/continue-code-fixIt | public | - | 200 | - | - | routes/continueCode.ts:37 | high |
| EP104 | PUT | /rest/continue-code-fixIt/apply/:continueCode | public | path:1 | 200 | 404 | - | routes/restoreProgress.ts:61 | high |
| EP105 | PUT | /rest/continue-code/apply/:continueCode | public | path:1 | 200 | 404 | - | routes/restoreProgress.ts:16 | high |
| EP106 | GET | /rest/country-mapping | public | - | 200 | 500 | - | routes/countryMapping.ts:10 | medium |
| EP107 | GET | /rest/deluxe-membership | BearerJWT | - | 200 | 400 | - | routes/deluxe.ts:60 | high |
| EP108 | POST | /rest/deluxe-membership | BearerJWT | body:inline | 200 | 400 | update User | routes/deluxe.ts:16 | high |
| EP109 | GET | /rest/image-captcha | BearerJWT | - | 200 | 400, 401 | create ImageCaptcha | routes/imageCaptcha.ts:12 | medium |
| EP110 | GET | /rest/languages | public | - | 200 | - | - | routes/languages.ts:12 | medium |
| EP111 | GET | /rest/memories | public | - | 200 | - | query Memory | routes/memory.ts:22 | high |
| EP112 | POST | /rest/memories | BearerJWT | body:inline | 200 | 400, 401 | create Memory | routes/memory.ts:10 | high |
| EP113 | GET | /rest/order-history | BearerJWT | - | 200 | 500 | query Order | routes/orderHistory.ts:11 | high |
| EP114 | GET | /rest/order-history/orders | BearerJWT | - | 200 | 403 | query Order | routes/orderHistory.ts:25 | high |
| EP115 | PUT | /rest/order-history/:id/delivery-status | BearerJWT | path:1, body:inline | 200 | 403 | update Order | routes/orderHistory.ts:32 | high |
| EP116 | GET | /rest/passkey/credentials | BearerJWT | - | 200 | 401 | query Passkey | routes/passkey.ts:241 | medium |
| EP117 | DELETE | /rest/passkey/credentials/:id | BearerJWT | path:1 | 204 | 401 | delete Passkey | routes/passkey.ts:262 | medium |
| EP118 | POST | /rest/passkey/login-options | public | body:inline | 200 | - | - | routes/passkey.ts:158 | medium |
| EP119 | POST | /rest/passkey/login-verify | PasskeyCeremonyToken | body:inline | 200 | 401 | read Passkey | routes/passkey.ts:180 | medium |
| EP120 | GET | /rest/passkey/register-options | BearerJWT | - | 200 | 401 | - | routes/passkey.ts:74 | medium |
| EP121 | POST | /rest/passkey/register-verify | BearerJWT | body:inline | 200 | 400, 401 | create Passkey | routes/passkey.ts:106 | medium |
| EP122 | POST | /rest/products/reviews | BearerJWT | body:inline | 200 | 400, 401, 403, 404 | update Review | routes/likeProductReviews.ts:16 | medium |
| EP123 | PATCH | /rest/products/reviews | BearerJWT | body:inline | 200 | 500 | update Review | routes/updateProductReviews.ts:14 | medium |
| EP124 | GET | /rest/products/search | public | query:1 | 200 | 500 | query Product | routes/search.ts:19 | medium |
| EP125 | GET | /rest/products/:id/reviews | public | path:1 | 200 | 400 | query Review | routes/showProductReviews.ts:28 | medium |
| EP126 | PUT | /rest/products/:id/reviews | public | path:1, body:inline | 201 | 500 | create Review | routes/createProductReviews.ts:14 | high |
| EP127 | GET | /rest/repeat-notification | public | query:1 | 200 | - | - | routes/repeatNotification.ts:9 | high |
| EP128 | GET | /rest/saveLoginIp | BearerJWT | header:1 | 200 | 401 | update User | routes/saveLoginIp.ts:14 | high |
| EP129 | GET | /rest/tags | public | - | 200 | - | - | routes/tags.ts:10 | medium |
| EP130 | GET | /rest/track-order/:id | public | path:1 | 200 | 400 | query Order | routes/trackOrder.ts:12 | medium |
| EP131 | GET | /rest/user/authentication-details | BearerJWT | - | 200 | 401 | query User | routes/authenticatedUsers.ts:10 | medium |
| EP132 | GET | /rest/user/change-password | BearerJWT | query:3 | 200 | 401, 404, 500 | update User | routes/changePassword.ts:12 | high |
| EP133 | POST | /rest/user/data-export | BearerJWT | body:inline | 200 | 401, 500 | query Memory | routes/dataExport.ts:15 | medium |
| EP134 | POST | /rest/user/login | public | body:LoginRequest | 200 | 401 | query User, upsert Basket | routes/login.ts:18 | high |
| EP135 | POST | /rest/user/reset-password | public | body:inline | 200 | 401, 429, 500 | update User | routes/resetPassword.ts:16 | high |
| EP136 | GET | /rest/user/security-question | public | query:1 | 200 | - | read SecurityAnswer | routes/securityQuestion.ts:11 | high |
| EP137 | GET | /rest/user/whoami | public | query:2 | 200 | - | - | routes/currentUser.ts:11 | medium |
| EP138 | GET | /rest/wallet/balance | BearerJWT | - | 200 | 401, 404 | read Wallet | routes/wallet.ts:10 | high |
| EP139 | PUT | /rest/wallet/balance | BearerJWT | body:inline | 200 | 402, 404 | update Wallet | routes/wallet.ts:21 | high |
| EP140 | GET | /rest/web3/nftMintListen | public | - | 200 | 500 | - | routes/nftMint.ts:13 | medium |
| EP141 | GET | /rest/web3/nftUnlocked | public | - | 200 | 500 | - | routes/checkKeys.ts:34 | high |
| EP142 | POST | /rest/web3/submitKey | public | body:inline | 200 | 401, 500 | - | routes/checkKeys.ts:6 | high |
| EP143 | POST | /rest/web3/walletExploitAddress | public | body:inline | 200 | 500 | - | routes/web3Wallet.ts:13 | medium |
| EP144 | POST | /rest/web3/walletNFTVerify | public | body:inline | 200 | 500 | - | routes/nftMint.ts:38 | high |
| EP145 | GET | /security.txt | public | - | 200 | - | - | routes/verify.ts:64 | medium |
| EP146 | POST | /snippets/fixes | public | body:inline | 200 | 404 | - | routes/vulnCodeFixes.ts:72 | medium |
| EP147 | GET | /snippets/fixes/:key | public | path:1 | 200 | 404 | - | routes/vulnCodeFixes.ts:58 | high |
| EP148 | POST | /snippets/verdict | public | body:inline | 200 | 404 | - | routes/vulnCodeSnippet.ts:70 | medium |
| EP149 | GET | /snippets/:challenge | public | path:1 | 200 | 404 | - | routes/vulnCodeSnippet.ts:42 | high |
| EP150 | WS | /socket.io/ | public | - | - | - | - | lib/startup/registerWebsocketEvents.ts:15 | medium |
| EP151 | GET | /support/logs/:file | public | path:1 | 200 | 403 | - | routes/logfileServer.ts:9 | medium |
| EP152 | GET | /the/devs/are/so/funny/they/hid/an/easter/egg/within/the/easter/egg | public | - | 200 | - | - | routes/easterEgg.ts:11 | high |
| EP153 | GET | /this/page/is/hidden/behind/an/incredibly/high/paywall/that/could/only/be/unlocked/by/sending/1btc/to/us | public | - | 200 | - | - | routes/premiumReward.ts:11 | medium |
| EP154 | GET | /video | public | header:1 | 200, 206 | - | - | routes/videoHandler.ts:18 | medium |
| EP155 | GET | /we/may/also/instruct/you/to/refuse/all/reasonably/necessary/responsibility | public | - | 200 | - | - | routes/privacyPolicyProof.ts:11 | medium |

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
