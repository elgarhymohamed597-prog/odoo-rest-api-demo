# -*- coding: utf-8 -*-
"""Product and customer catalog queries."""

from __future__ import annotations

import logging
from typing import Any

from odoo.http import request

from ..utils.validators import optional_int
from .serializers import serialize_partner, serialize_product

_logger = logging.getLogger(__name__)

DEFAULT_LIMIT = 80
MAX_LIMIT = 200


def _pagination_args() -> tuple[int, int]:
    """Read ``limit`` / ``offset`` query parameters with safe defaults."""
    args = request.httprequest.args
    limit = optional_int(args.get("limit"), "limit") or DEFAULT_LIMIT
    offset = optional_int(args.get("offset"), "offset") or 0
    limit = max(1, min(limit, MAX_LIMIT))
    offset = max(0, offset)
    return limit, offset


def list_products() -> dict[str, Any]:
    """Return a paginated list of active products visible to the API user."""
    limit, offset = _pagination_args()
    env = request.env(user=request.api_user.id)
    Product = env["product.product"]

    domain: list[Any] = [("sale_ok", "=", True), ("active", "=", True)]
    search = request.httprequest.args.get("search")
    if search:
        domain += [
            "|",
            "|",
            ("name", "ilike", search),
            ("default_code", "ilike", search),
            ("barcode", "ilike", search),
        ]

    total = Product.search_count(domain)
    products = Product.search(domain, limit=limit, offset=offset, order="id desc")
    _logger.debug("Listed %s products (total=%s)", len(products), total)

    return {
        "count": len(products),
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [serialize_product(p) for p in products],
    }


def list_customers() -> dict[str, Any]:
    """Return a paginated list of customers (partners with customer rank)."""
    limit, offset = _pagination_args()
    env = request.env(user=request.api_user.id)
    Partner = env["res.partner"]

    domain: list[Any] = [("customer_rank", ">", 0), ("active", "=", True)]
    search = request.httprequest.args.get("search")
    if search:
        domain += [
            "|",
            "|",
            ("name", "ilike", search),
            ("email", "ilike", search),
            ("phone", "ilike", search),
        ]

    total = Partner.search_count(domain)
    partners = Partner.search(domain, limit=limit, offset=offset, order="id desc")
    _logger.debug("Listed %s customers (total=%s)", len(partners), total)

    return {
        "count": len(partners),
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [serialize_partner(p) for p in partners],
    }
