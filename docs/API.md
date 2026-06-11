# API Reference

The web dashboard is backed by a small JSON REST API under the `/api` prefix.
All endpoints require an authenticated session (log in at `/login`). All
**state-changing** requests (`POST`) require a CSRF token.

## Authentication

Authentication is **session-based**:

1. `POST /login` with form fields `username` and `password` establishes a
   session cookie.
2. The dashboard page embeds a CSRF token (`data-csrf` attribute), which the
   client sends back as the `X-CSRF-Token` header on every `POST`.

| Response | Meaning |
| --- | --- |
| `401 Unauthorized` | No valid session — log in first |
| `403 Forbidden` | Missing/invalid CSRF token |
| `422 Unprocessable Entity` | Input validation failed (`{"error": "..."}`) |

## Conventions

- Request and response bodies are **JSON**.
- Successful creates return **`201 Created`** with the created resource.
- Timestamps are ISO-8601 strings; dates are `YYYY-MM-DD`.

---

## Endpoints

### Dashboard stats

```http
GET /api/stats
```

```json
{
  "customers": 4,
  "products": 4,
  "orders": 3,
  "order_details": 2,
  "cancellations": 1,
  "total_stock": 4580
}
```

### Customers

```http
GET  /api/customers
POST /api/customers
```

Create body:

```json
{ "customer_name": "Aarav Sharma", "product_name": "Wireless Headphones" }
```

### Products

```http
GET  /api/products
POST /api/products
```

Create body:

```json
{
  "seller_name": "TechWorld",
  "product_type": "Audio",
  "product_brand": "SonicPro",
  "products_available": 1200
}
```

> `products_available` must be between `0` and `MAX_STOCK_PER_PRODUCT` (default 3000).

### Orders

```http
GET  /api/orders
POST /api/orders
```

Create body:

```json
{ "customer_name": "Aarav Sharma", "product_name": "Wireless Headphones", "demanding_quantity": 2 }
```

### Order (delivery) details

```http
GET  /api/order-details
POST /api/order-details
```

Create body:

```json
{
  "customer_name": "Aarav Sharma",
  "mobile_number": "+91 98765 43210",
  "address": "12 MG Road, Bengaluru",
  "date_to_deliver": "2026-07-01"
}
```

### Cancellations

```http
GET  /api/cancellations
POST /api/cancellations
```

Create body:

```json
{
  "customer_name": "Vivaan Mehta",
  "order_number": "ORD-1003",
  "products_contained": "Bluetooth Speaker",
  "reason_for_cancelling": "Found a better price",
  "confirmed": true
}
```

---

## Example: full create flow with `curl`

```bash
# 1. Log in and store the session cookie
curl -c cookies.txt -d "username=admin&password=admin123" http://127.0.0.1:5000/login

# 2. Scrape the CSRF token from the dashboard
TOKEN=$(curl -s -b cookies.txt http://127.0.0.1:5000/ | grep -oP 'data-csrf="\K[^"]+')

# 3. Create a customer
curl -b cookies.txt \
  -H "Content-Type: application/json" \
  -H "X-CSRF-Token: $TOKEN" \
  -d '{"customer_name":"Alice","product_name":"Laptop"}' \
  http://127.0.0.1:5000/api/customers
```

## Health check

```http
GET /healthz   →   {"status": "ok"}
```

Useful for load balancers and uptime monitoring (no auth required).
