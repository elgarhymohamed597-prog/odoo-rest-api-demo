# Odoo REST API Demo

[![Odoo](https://img.shields.io/badge/Odoo-18.0-purple.svg)](https://www.odoo.com)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![API](https://img.shields.io/badge/API-REST%20v1-orange.svg)](API.md)

Production-style REST API layer for **Odoo Community 18** with Bearer Token
authentication, unified JSON responses, request logging, and a clean service-oriented
architecture.

Built as a **portfolio / open-source reference** for real integrations
(mobile apps, storefronts, middleware) — not a toy snippet.

![Banner](static/description/banner.png)

---

## Features

- **Bearer Token auth** — tokens stored in `api.demo.token`, generated via `secrets.token_hex()`
- **Versioned JSON API** — `/api/v1/...` with consistent success / error envelopes
- **Core business endpoints** — products, customers, sales orders (list + create)
- **Clean architecture** — thin controllers, reusable `services/` + `utils/`
- **Admin-only token UI** — manage tokens under Settings → Technical
- **Logging & validation** — every request logged; headers, payload, and records validated
- **Postman collection** — ready-to-import collection for all routes
- **Automated tests** — model + HTTP cases under `tests/`

---

## Quick start

```bash
# 1. Add the module to your addons path, then:
./odoo-bin -c odoo.conf -d YOUR_DB -i odoo_rest_api_demo

# 2. Obtain a token
curl -X POST "http://localhost:8069/api/v1/auth/login?db=YOUR_DB" \
  -H "Content-Type: application/json" \
  -d '{"login":"admin","password":"admin"}'

# 3. Call a protected endpoint
curl "http://localhost:8069/api/v1/products?db=YOUR_DB" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Full install steps: **[INSTALL.md](INSTALL.md)**  
Endpoint reference: **[API.md](API.md)**

---

## Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/v1/auth/login` | Public | Login and receive a Bearer token |
| `GET` | `/api/v1/products` | Bearer | List sellable products |
| `GET` | `/api/v1/customers` | Bearer | List customers |
| `GET` | `/api/v1/orders` | Bearer | List sales orders |
| `POST` | `/api/v1/orders` | Bearer | Create a draft sales order |

---

## Response format

**Success**

```json
{
  "success": true,
  "data": {}
}
```

**Error**

```json
{
  "success": false,
  "message": "Human-readable error message."
}
```

---

## Architecture

```text
odoo_rest_api_demo/
├── controllers/     # HTTP routes only (thin)
├── services/        # Business logic & serializers
├── utils/           # Response, validation, decorators, exceptions
├── models/          # api.demo.token
├── security/        # ACL (Administrators only)
├── views/           # Backend token management
├── tests/           # Automated tests
├── postman/         # Postman collection
└── screenshots/     # README visuals
```

Design goals:

1. Controllers never contain business rules.
2. Every API error maps to a typed `ApiError` and a JSON envelope.
3. Auth is a reusable decorator (`@require_bearer_auth`).
4. Serialization lives in one place (`services/serializers.py`).

---

## Screenshots

| Login | Products | Backend tokens |
|-------|----------|----------------|
| ![Login](screenshots/01_login.png) | ![Products](screenshots/02_products.png) | ![Tokens](screenshots/03_token_backend.png) |

> Replace placeholders in `screenshots/` with real captures before publishing.

---

## Security notes

- Only members of **Administration / Settings** (`base.group_system`) can manage tokens in the UI.
- Treat Bearer tokens like passwords; archive (`active=False`) to revoke.
- Always use HTTPS in production.
- Prefer a dedicated API user with least privilege for integrations.

---

## Compatibility

| Component | Version |
|-----------|---------|
| Odoo | Community **18.0** |
| Python | **3.11+** |
| Dependencies | `base`, `product`, `sale` |

---

## Testing with Postman

Import [`postman/Odoo_REST_API_Demo.postman_collection.json`](postman/Odoo_REST_API_Demo.postman_collection.json).

Collection variables:

- `base_url` — e.g. `http://localhost:8069`
- `db` — your database name
- `token` — filled automatically after **Login**

---

## License

The source code is released under the **[MIT License](LICENSE)**.

> In `__manifest__.py`, Odoo does not offer a native `MIT` selection value, so
> the module declares `Other OSI approved licence` (the closest built-in option).
> The legal terms of this repository remain MIT.

---

## Author

Built as a professional Odoo portfolio module.  
Issues and PRs welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
