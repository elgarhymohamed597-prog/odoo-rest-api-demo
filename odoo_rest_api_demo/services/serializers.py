# -*- coding: utf-8 -*-
"""Pure serialization helpers — no ORM side effects."""

from __future__ import annotations

from typing import Any

from odoo.models import Model


def serialize_product(product: Model) -> dict[str, Any]:
    """Serialize a ``product.product`` record for the API."""
    return {
        "id": product.id,
        "name": product.display_name,
        "default_code": product.default_code or "",
        "barcode": product.barcode or "",
        "list_price": product.list_price,
        "currency": product.currency_id.name if product.currency_id else "",
        "type": product.type,
        "active": product.active,
    }


def serialize_partner(partner: Model) -> dict[str, Any]:
    """Serialize a ``res.partner`` (customer) record for the API."""
    return {
        "id": partner.id,
        "name": partner.name,
        "email": partner.email or "",
        "phone": partner.phone or "",
        "mobile": partner.mobile or "",
        "street": partner.street or "",
        "city": partner.city or "",
        "country": partner.country_id.code if partner.country_id else "",
        "is_company": partner.is_company,
        "customer_rank": partner.customer_rank,
    }


def serialize_order_line(line: Model) -> dict[str, Any]:
    """Serialize a ``sale.order.line`` record for the API."""
    return {
        "id": line.id,
        "product_id": line.product_id.id,
        "product_name": line.product_id.display_name,
        "product_uom_qty": line.product_uom_qty,
        "price_unit": line.price_unit,
        "price_subtotal": line.price_subtotal,
        "price_total": line.price_total,
    }


def serialize_order(order: Model) -> dict[str, Any]:
    """Serialize a ``sale.order`` record for the API."""
    return {
        "id": order.id,
        "name": order.name,
        "state": order.state,
        "date_order": order.date_order,
        "partner_id": order.partner_id.id,
        "partner_name": order.partner_id.name,
        "amount_untaxed": order.amount_untaxed,
        "amount_tax": order.amount_tax,
        "amount_total": order.amount_total,
        "currency": order.currency_id.name if order.currency_id else "",
        "lines": [serialize_order_line(line) for line in order.order_line],
    }
