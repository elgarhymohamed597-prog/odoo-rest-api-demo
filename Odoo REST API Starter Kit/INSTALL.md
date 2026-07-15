# Installation Guide

This guide covers installing **odoo_rest_api_starter** on **Odoo Community 18**.

## Requirements

| Requirement | Version / notes |
|-------------|-----------------|
| Odoo | Community **18.0** |
| Python | **3.11** or newer |
| Modules | `base`, `product`, `sale` (installed automatically as dependencies) |
| Database | PostgreSQL (as required by Odoo) |

## 1. Place the module

Clone or copy this repository into an addons directory listed in your Odoo
configuration. The folder **must** be named `odoo_rest_api_starter` (Odoo uses
the directory name as the technical module name):

```ini
[options]
addons_path = /path/to/odoo/addons,/path/to/custom/addons
```

Example layout:

```text
custom/addons/
└── odoo_rest_api_starter/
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

1. Remove the “Apps” filter if needed and search for **Odoo REST API Starter Kit**.
2. Click **Install**.

Or install from the command line:

```bash
./odoo-bin -c /path/to/odoo.conf -d YOUR_DATABASE -i odoo_rest_api_starter --stop-after-init
```

## 4. Verify installation

1. Open **Settings → Technical → REST API Starter → API Tokens**.
2. Confirm the list view loads (empty until the first login).
3. Call the login endpoint (see below).

### Multi-database header (recommended)

When several databases exist, send the database name in a header on every API call:

```http
X-Odoo-Database: YOUR_DATABASE
```

Add the module to `server_wide_modules` so the header works immediately after
server start (without waiting for another request to load the addon):

```ini
server_wide_modules = base,web,odoo_rest_api_demo
```

If you renamed the folder to `odoo_rest_api_starter`, use that technical name instead.

### Smoke-test login

```bash
curl -X POST "http://localhost:8069/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -H "X-Odoo-Database: YOUR_DATABASE" \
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
  -i odoo_rest_api_starter \
  --test-tags odoo_rest_api_starter
```

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| HTML `404 Not Found` on `/api/v1/...` | Multi-DB without `X-Odoo-Database`, or module not loaded server-wide yet | Send header `X-Odoo-Database: YOUR_DB`, add module to `server_wide_modules`, restart Odoo |
| Module not listed in Apps | Wrong `addons_path` / list not updated | Fix path, restart, Update Apps List |
| `404` with header set | Module not installed on that database | Install the module on the selected DB, restart |
| Header ignored / wrong DB | Typo in header name or dbfilter rejects the name | Use exact header `X-Odoo-Database` and a valid DB name |
| `401 Invalid login or password` | Wrong credentials | Use the real admin password for that database |
| `401 Invalid or inactive Bearer token` | Wrong / archived token | Login again or reactivate token |
| ACL errors creating orders | API user lacks Sales rights | Grant Sales / appropriate groups |

## Next steps

- Read the full contract in **[API.md](API.md)**
- Import the Postman collection from `postman/`
- Explore the architecture and extend the service layer for your domain
