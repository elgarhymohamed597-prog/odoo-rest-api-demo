# -*- coding: utf-8 -*-
"""Sales order endpoints."""

from __future__ import annotations

from odoo import http

from ..services import order_service
from ..utils.decorators import api_endpoint, require_bearer_auth
from ..utils.response import success_response


class ApiOrderController(http.Controller):
    """Authenticated sales-order routes under ``/api/v1/orders``."""

    @http.route(
        "/api/v1/orders",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @api_endpoint
    @require_bearer_auth
    def list_orders(self, **kwargs):
        """List sales orders.

        Query parameters:
            * ``limit`` / ``offset`` — pagination
            * ``state`` — optional order state filter
            * ``partner_id`` — optional customer filter

        Requires ``Authorization: Bearer <token>``.
        """
        data = order_service.list_orders()
        return success_response(data)

    @http.route(
        "/api/v1/orders",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @api_endpoint
    @require_bearer_auth
    def create_order(self, **kwargs):
        """Create a draft sales order.

        Request body (JSON)::

            {
                "partner_id": 7,
                "order_lines": [
                    {"product_id": 12, "product_uom_qty": 2, "price_unit": 100.0}
                ],
                "note": "Optional note"
            }

        Requires ``Authorization: Bearer <token>``.
        """
        data = order_service.create_order()
        return success_response(data, status=201)
