# -*- coding: utf-8 -*-
"""Customer catalog endpoints."""

from __future__ import annotations

from odoo import http

from ..services import catalog_service
from ..utils.decorators import api_endpoint, require_bearer_auth
from ..utils.response import success_response


class ApiCustomerController(http.Controller):
    """Authenticated customer routes under ``/api/v1/customers``."""

    @http.route(
        "/api/v1/customers",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @api_endpoint
    @require_bearer_auth
    def list_customers(self, **kwargs):
        """List customers (partners with ``customer_rank > 0``).

        Query parameters:
            * ``limit``  — page size (default 80, max 200)
            * ``offset`` — pagination offset
            * ``search`` — optional name / email / phone filter

        Requires ``Authorization: Bearer <token>``.
        """
        data = catalog_service.list_customers()
        return success_response(data)
