# API Gateway and Best Practices

## 1. Introduction
An API Gateway is the single public entry point for a microservices application. It receives client requests, identifies the target service, forwards requests and returns responses. Clients do not need to know internal service addresses.

## 2. Proposed Gateway Architecture

![Microservices Architecture](../Diagram/Micro%20service%20Architecture.png)

Client → API Gateway (8080) → Internal microservice → Service-owned database

The gateway uses Node.js and Express.js. Docker Compose provides internal service networking. Only the gateway port should be exposed publicly; production traffic should use HTTPS.

## 3. Proposed Service Routing

Base URL (local development): `http://localhost:8080/api/v1`

| Service | Internal port | Route prefix |
|---|---:|---|
| User | 3001 | `/users` |
| Restaurant | 3002 | `/restaurants` |
| Menu | 3003 | `/menu` |
| Cart | 3004 | `/cart` |
| Order | 3005 | `/orders` |
| Payment | 3006 | `/payments` |
| Tracking | 3007 | `/tracking` |
| Delivery | 3008 | `/delivery` |

## 4. Proposed REST API Endpoints
All paths below are relative to `/api/v1`, except `/health`.

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/users/register` | Register account | Public |
| POST | `/users/login` | Authenticate and obtain token | Public |
| GET | `/restaurants` | Browse restaurants | Public |
| GET | `/restaurants/:id` | Restaurant details | Public |
| GET | `/menu` | List food items | Public |
| GET | `/menu/:id` | Food item details | Public |
| POST | `/menu` | Create menu item | Restaurant admin |
| PUT | `/menu/:id` | Update menu item | Restaurant admin |
| DELETE | `/menu/:id` | Delete menu item | Restaurant admin |
| GET | `/cart` | View cart | Customer |
| POST | `/cart/items` | Add item | Customer |
| PATCH | `/cart/items/:id` | Update quantity | Customer |
| DELETE | `/cart/items/:id` | Remove item | Customer |
| POST | `/orders` | Place order | Customer |
| GET | `/orders` | List permitted orders | Customer / admin |
| GET | `/orders/:id` | Order details | Owner / authorized admin |
| PATCH | `/orders/:id/status` | Update order status | Authorized admin |
| POST | `/payments` | Initiate payment | Order owner |
| GET | `/payments/:id` | Payment status | Owner / authorized admin |
| POST | `/payments/webhook` | Receive verified payment events | Payment provider |
| GET | `/tracking/:orderId` | Track order | Owner / authorized staff |
| POST | `/delivery` | Assign delivery | Authorized admin |
| GET | `/delivery/assignments` | View assigned deliveries | Delivery personnel |
| PATCH | `/delivery/:id/status` | Update delivery progress | Assigned personnel |
| GET | `/health` (root path) | Application health | Operational access |

## 5. Sample API Request

`POST /api/v1/orders`

Headers: `Content-Type: application/json`, `Authorization: Bearer <token>`

```json
{
  "items": [{"foodId": "1", "quantity": 2}],
  "address": "Sample delivery address"
}
```

The server must validate quantities and availability and calculate the total using trusted menu prices. Prices should be stored as integer paise.

## 6. HTTP Status Codes
| Code | Meaning |
|---:|---|
| 200 | Successful request |
| 201 | Resource created |
| 400 | Invalid input |
| 401 | Authentication required or invalid |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 409 | Conflict or duplicate resource |
| 429 | Rate limit exceeded |
| 500 | Unexpected server error |
| 503 | Service unavailable |

## 7. API Best Practices
- Use resource-oriented URLs, appropriate HTTP methods and versioning.
- Use JSON with consistent response and error formats; never expose stack traces or secrets.
- Validate request bodies, parameters and identifiers at service boundaries.
- Authenticate protected endpoints using short-lived signed JWTs; enforce resource ownership and roles within each service.
- Hash passwords with bcrypt or Argon2; store secrets in environment variables or a secret manager.
- Enforce HTTPS, rate limits, restricted CORS and request size limits in production.
- Use bounded timeouts; retry only safe or explicitly idempotent operations.
- Use idempotency keys for order and payment creation to prevent duplicates.
- Verify payment webhook signatures and reconcile payment status with the provider. Never store raw card details.
- Use request IDs, structured logs, health checks and metrics; avoid logging personal data or tokens.
- Document endpoints using OpenAPI and test positive and negative cases with Postman.

## 8. Current Prototype vs Proposed Design
The current gateway forwards `/users`, `/menu` and `/orders` to ports 3001, 3002 and 3003 respectively. It forwards authorization headers and applies a request timeout; authentication and authorization occur in the relevant service routes. The eight-service routing table above is the target design and requires code and Docker configuration changes. Rate limiting, HTTPS, persistent databases and payment integration are not implemented in the current prototype.
