# API Reference

Base path: `/api/v1`

All responses are **JSON only** and use a unified envelope.

---

## Conventions

### Success

```json
{
  "success": true,
  "data": {}
}
```

### Error

```json
{
  "success": false,
  "message": "Description of what went wrong."
}
```

### Authentication

Protected routes require:

```http
Authorization: Bearer <token>
```

Obtain a token from `POST /api/v1/auth/login`.

### Database selection

With multiple databases, send the database name in a request header:

```http
X-Odoo-Database: YOUR_DATABASE
```

> Tip: add this module to `server_wide_modules` in `odoo.conf` so the header
> is honoured from the first request after server start (see INSTALL.md).

### Content type

For `POST` endpoints send:

```http
Content-Type: application/json
```

---

## POST `/api/v1/auth/login`

Authenticate an Odoo user and issue a Bearer token.

**Auth:** none (public)

### Request body

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `login` | string | yes | Odoo login (email / username) |
| `password` | string | yes | User password |

```json
{
  "login": "admin",
  "password": "admin"
}
```

### Success `200`

```json
{
  "success": true,
  "data": {
    "token": "a1b2c3…",
    "token_type": "Bearer",
    "user": {
      "id": 2,
      "name": "Administrator",
      "login": "admin"
    }
  }
}
```

### Errors

| Status | When |
|--------|------|
| `400` | Missing / invalid JSON body |
| `401` | Invalid credentials or inactive user |

---

## GET `/api/v1/products`

List sellable, active products (`sale_ok=True`).

**Auth:** Bearer

### Query parameters

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `limit` | int | `80` | Page size (max `200`) |
| `offset` | int | `0` | Pagination offset |
| `search` | string | — | Filter by name / internal reference / barcode |

### Success `200`

```json
{
  "success": true,
  "data": {
    "count": 1,
    "total": 42,
    "limit": 80,
    "offset": 0,
    "items": [
      {
        "id": 12,
        "name": "Desk",
        "default_code": "DESK001",
        "barcode": "",
        "list_price": 100.0,
        "currency": "USD",
        "type": "consu",
        "active": true
      }
    ]
  }
}
```

### Errors

| Status | When |
|--------|------|
| `401` | Missing / invalid Authorization header or token |

---

## GET `/api/v1/customers`

List partners with `customer_rank > 0`.

**Auth:** Bearer

### Query parameters

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `limit` | int | `80` | Page size (max `200`) |
| `offset` | int | `0` | Pagination offset |
| `search` | string | — | Filter by name / email / phone |

### Success `200`

```json
{
  "success": true,
  "data": {
    "count": 1,
    "total": 10,
    "limit": 80,
    "offset": 0,
    "items": [
      {
        "id": 7,
        "name": "Azure Interior",
        "email": "azure@example.com",
        "phone": "",
        "mobile": "",
        "street": "",
        "city": "",
        "country": "US",
        "is_company": true,
        "customer_rank": 1
      }
    ]
  }
}
```

---

## GET `/api/v1/orders`

List sales orders visible to the authenticated user.

**Auth:** Bearer

### Query parameters

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `limit` | int | `80` | Page size (max `200`) |
| `offset` | int | `0` | Pagination offset |
| `state` | string | — | Filter by order state (`draft`, `sale`, …) |
| `partner_id` | int | — | Filter by customer |

### Success `200`

```json
{
  "success": true,
  "data": {
    "count": 1,
    "total": 3,
    "limit": 80,
    "offset": 0,
    "items": [
      {
        "id": 1,
        "name": "S00001",
        "state": "draft",
        "date_order": "2026-07-12 09:00:00",
        "partner_id": 7,
        "partner_name": "Azure Interior",
        "amount_untaxed": 200.0,
        "amount_tax": 0.0,
        "amount_total": 200.0,
        "currency": "USD",
        "lines": [
          {
            "id": 1,
            "product_id": 12,
            "product_name": "Desk",
            "product_uom_qty": 2.0,
            "price_unit": 100.0,
            "price_subtotal": 200.0,
            "price_total": 200.0
          }
        ]
      }
    ]
  }
}
```

---

## POST `/api/v1/orders`

Create a **draft** sales order.

**Auth:** Bearer

### Request body

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `partner_id` | int | yes | Customer (`res.partner`) id |
| `order_lines` | array | yes | Non-empty list of lines |
| `order_lines[].product_id` | int | yes | `product.product` id |
| `order_lines[].product_uom_qty` | number | no | Quantity (default `1`) |
| `order_lines[].price_unit` | number | no | Unit price (default: product list price) |
| `note` | string | no | Optional order note |

```json
{
  "partner_id": 7,
  "order_lines": [
    {
      "product_id": 12,
      "product_uom_qty": 2,
      "price_unit": 100.0
    }
  ],
  "note": "Created via REST API"
}
```

### Success `201`

```json
{
  "success": true,
  "data": {
    "id": 15,
    "name": "S00015",
    "state": "draft",
    "partner_id": 7,
    "partner_name": "Azure Interior",
    "amount_total": 200.0,
    "lines": []
  }
}
```

### Errors

| Status | When |
|--------|------|
| `400` | Invalid / incomplete JSON payload |
| `401` | Missing or invalid Bearer token |
| `404` | Unknown `partner_id` or `product_id` |

---

## HTTP status summary

| Code | Meaning |
|------|---------|
| `200` | OK |
| `201` | Created |
| `400` | Validation error |
| `401` | Authentication failure |
| `403` | Authorization failure |
| `404` | Resource not found |
| `500` | Unexpected server error |

---

## cURL examples

```bash
# Login
TOKEN=$(curl -s -X POST "http://localhost:8069/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -H "X-Odoo-Database: odoo18" \
  -d '{"login":"admin","password":"admin"}' | jq -r '.data.token')

# Products
curl "http://localhost:8069/api/v1/products?limit=10" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Odoo-Database: odoo18"

# Create order
curl -X POST "http://localhost:8069/api/v1/orders" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Odoo-Database: odoo18" \
  -H "Content-Type: application/json" \
  -d '{"partner_id":7,"order_lines":[{"product_id":12,"product_uom_qty":1}]}'
```
