# -*- coding: utf-8 -*-
{
    "name": "Odoo REST API Starter Kit",
    "version": "18.0.1.0.0",
    "category": "Technical",
    "summary": "Production-ready REST API starter with Bearer Token authentication for Odoo 18",
    "description": """
Odoo REST API Starter Kit
=========================

A production-ready REST API starter for Odoo Community 18.

Features
--------
* Bearer Token authentication with secure token storage
* Versioned JSON REST endpoints (``/api/v1/...``)
* Unified success / error response format
* Request logging and reusable validation helpers
* Clean, extensible architecture suitable for real projects

Endpoints
---------
* ``POST /api/v1/auth/login`` — Authenticate and obtain a Bearer token
* ``GET  /api/v1/products``  — List products
* ``GET  /api/v1/customers`` — List customers
* ``GET  /api/v1/orders``    — List sales orders
* ``POST /api/v1/orders``    — Create a sales order

Use this module as a starting point for custom Odoo integrations
(mobile apps, storefronts, middleware, and business platforms).
    """,
    "author": "Mohamed Ramah",
    "website": "https://github.com/elgarhymohamed597-prog/odoo-rest-api-starter",
    "maintainers": ["elgarhymohamed597-prog"],
    # Project is MIT-licensed (see LICENSE). Odoo stores this as the
    # closest built-in selection value (MIT is not a native option).
    "license": "Other OSI approved licence",
    "application": False,
    "installable": True,
    "auto_install": False,
    "depends": [
        "base",
        "product",
        "sale",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/api_demo_token_views.xml",
    ],
    "demo": [],
    "images": [
        "static/description/banner.png",
        "screenshots/01_login.png",
        "screenshots/02_products.png",
        "screenshots/04_orders.png",
        "screenshots/03_token_backend.png",
    ],
    "external_dependencies": {
        "python": [],
    },
}
