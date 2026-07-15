# -*- coding: utf-8 -*-
"""Product catalog endpoints."""

from __future__ import annotations

from odoo import http

from ..services import catalog_service
from ..utils.decorators import api_endpoint, require_bearer_auth
from ..utils.response import success_response


class ApiProductController(http.Controller):
    """Authenticated product routes under ``/api/v1/products``."""

    @http.route(
        "/api/v1/products",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @api_endpoint
    @require_bearer_auth
    def list_products(self, **kwargs):
        """List sellable products.

        Query parameters:
            * ``limit``  — page size (default 80, max 200)
            * ``offset`` — pagination offset
            * ``search`` — optional name / code / barcode filter

        Requires ``Authorization: Bearer <token>``.
        """
        data = catalog_service.list_products()
        return success_response(data)
