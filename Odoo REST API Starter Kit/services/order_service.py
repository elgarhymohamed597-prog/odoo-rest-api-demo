# -*- coding: utf-8 -*-
"""Sales order query and creation services."""

from __future__ import annotations

import logging
from typing import Any

from odoo.http import request

from ..utils.exceptions import NotFoundError, ValidationError
from ..utils.validators import get_json_body, optional_float, optional_int, require_fields
from .serializers import serialize_order

_logger = logging.getLogger(__name__)

DEFAULT_LIMIT = 80
MAX_LIMIT = 200


def list_orders() -> dict[str, Any]:
    """Return a paginated list of sales orders for the authenticated user."""
    args = request.httprequest.args
    limit = optional_int(args.get("limit"), "limit") or DEFAULT_LIMIT
    offset = optional_int(args.get("offset"), "offset") or 0
    limit = max(1, min(limit, MAX_LIMIT))
    offset = max(0, offset)

    env = request.env(user=request.api_user.id)
    SaleOrder = env["sale.order"]

    domain: list[Any] = []
    state = args.get("state")
    if state:
        domain.append(("state", "=", state))

    partner_id = optional_int(args.get("partner_id"), "partner_id")
    if partner_id:
        domain.append(("partner_id", "=", partner_id))

    total = SaleOrder.search_count(domain)
    orders = SaleOrder.search(domain, limit=limit, offset=offset, order="id desc")
    _logger.debug("Listed %s orders (total=%s)", len(orders), total)

    return {
        "count": len(orders),
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [serialize_order(o) for o in orders],
    }


def create_order() -> dict[str, Any]:
    """Create a draft sales order from the JSON payload.

    Expected body::

        {
            "partner_id": 7,
            "order_lines": [
                {"product_id": 12, "product_uom_qty": 2, "price_unit": 100.0}
            ]
        }

    ``price_unit`` is optional; when omitted, the product list price is used.
    """
    payload = get_json_body()
    require_fields(payload, "partner_id", "order_lines")

    partner_id = optional_int(payload.get("partner_id"), "partner_id")
    if not partner_id:
        raise ValidationError("'partner_id' is required.")

    lines_raw = payload.get("order_lines")
    if not isinstance(lines_raw, list) or not lines_raw:
        raise ValidationError("'order_lines' must be a non-empty list.")

    env = request.env(user=request.api_user.id)
    partner = env["res.partner"].browse(partner_id)
    if not partner.exists():
        raise NotFoundError(f"Customer with id={partner_id} was not found.")

    order_line_commands: list[tuple[int, int, dict[str, Any]]] = []
    for index, line in enumerate(lines_raw):
        if not isinstance(line, dict):
            raise ValidationError(f"order_lines[{index}] must be an object.")

        product_id = optional_int(line.get("product_id"), "product_id")
        if not product_id:
            raise ValidationError(f"order_lines[{index}].product_id is required.")

        product = env["product.product"].browse(product_id)
        if not product.exists():
            raise NotFoundError(
                f"Product with id={product_id} was not found "
                f"(order_lines[{index}])."
            )

        qty = optional_float(line.get("product_uom_qty"), "product_uom_qty")
        if qty is None:
            qty = 1.0
        if qty <= 0:
            raise ValidationError(
                f"order_lines[{index}].product_uom_qty must be greater than 0."
            )

        price_unit = optional_float(line.get("price_unit"), "price_unit")
        if price_unit is None:
            price_unit = product.list_price

        order_line_commands.append(
            (
                0,
                0,
                {
                    "product_id": product.id,
                    "product_uom_qty": qty,
                    "price_unit": price_unit,
                },
            )
        )

    order_vals: dict[str, Any] = {
        "partner_id": partner.id,
        "order_line": order_line_commands,
    }
    note = payload.get("note")
    if note:
        order_vals["note"] = str(note)

    order = env["sale.order"].create(order_vals)
    _logger.info(
        "Created sale.order id=%s name=%s by user_id=%s",
        order.id,
        order.name,
        request.api_user.id,
    )
    return serialize_order(order)
