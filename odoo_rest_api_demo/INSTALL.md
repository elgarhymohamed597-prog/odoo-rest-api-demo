# Installation Guide

This guide covers installing **odoo_rest_api_demo** on **Odoo Community 18**.

## Requirements

| Requirement | Version / notes |
|-------------|-----------------|
| Odoo | Community **18.0** |
| Python | **3.11** or newer |
| Modules | `base`, `product`, `sale` (installed automatically as dependencies) |
| Database | PostgreSQL (as required by Odoo) |

## 1. Place the module

Copy (or clone) the `odoo_rest_api_demo` folder into an addons directory that is
listed in your Odoo configuration:

```ini
[options]
addons_path = /path/to/odoo/addons,/path/to/custom/addons
```

Example layout:

```text
custom/addons/
└── odoo_rest_api_demo/
    ├── __manifest__.py
    ├── controllers/
    ├── models/
    └── ...
```

## 2. Update the Apps list

1. Start (or restart) the Odoo server.
2. Log in as **Administrator**.
3. Enable **Developer Mode** (Settings → Activate the developer mode).
4. Go to **Apps** → **Update Apps List**.

## 3. Install the module

1. Remove the “Apps” filter if needed and search for **Odoo REST API Demo**.
2. Click **Install**.

Or install from the command line:

```bash
./odoo-bin -c /path/to/odoo.conf -d YOUR_DATABASE -i odoo_rest_api_demo --stop-after-init
```

## 4. Verify installation

1. Open **Settings → Technical → REST API Demo → API Tokens**.
2. Confirm the list view loads (empty until the first login).
3. Call the login endpoint (see below).

### Smoke-test login

When several databases exist, pass `db` as a query parameter:

```bash
curl -X POST "http://localhost:8069/api/v1/auth/login?db=YOUR_DATABASE" \
  -H "Content-Type: application/json" \
  -d "{\"login\":\"admin\",\"password\":\"YOUR_PASSWORD\"}"
```

Expected shape:

```json
{
  "success": true,
  "data": {
    "token": "...",
    "token_type": "Bearer",
    "user": { "id": 2, "name": "Administrator", "login": "admin" }
  }
}
```

## 5. Configure access (recommended)

For production integrations:

1. Create a dedicated **API user** with only the access rights required by your use case.
2. Use that user’s credentials with `POST /api/v1/auth/login`.
3. Store the returned Bearer token securely (environment variable / secret manager).
4. Revoke tokens by archiving them in **API Tokens** (`Active = False`).

## 6. Run tests (optional)

```bash
./odoo-bin -c /path/to/odoo.conf -d YOUR_TEST_DB \
  --test-enable --stop-after-init \
  -i odoo_rest_api_demo \
  --test-tags odoo_rest_api_demo
```

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Module not listed in Apps | Wrong `addons_path` / list not updated | Fix path, restart, Update Apps List |
| `404` on `/api/v1/...` | Module not installed or server not restarted | Install module, restart Odoo |
| `Authentication failed` / no DB | Multi-DB without `db` param | Append `?db=YOUR_DATABASE` |
| `401 Invalid or inactive Bearer token` | Wrong / archived token | Login again or reactivate token |
| ACL errors creating orders | API user lacks Sales rights | Grant Sales / appropriate groups |

## Next steps

- Read the full contract in **[API.md](API.md)**
- Import the Postman collection from `postman/`
- Replace screenshots in `screenshots/` before publishing your fork
