# -*- coding: utf-8 -*-
"""Authentication endpoints."""

from __future__ import annotations

from odoo import http

from ..services import auth_service
from ..utils.decorators import api_endpoint
from ..utils.response import success_response


class ApiAuthController(http.Controller):
    """Public authentication routes under ``/api/v1/auth``."""

    @http.route(
        "/api/v1/auth/login",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @api_endpoint
    def login(self, **kwargs):
        """Authenticate with login/password and return a Bearer token.

        Request body (JSON)::

            {"login": "admin", "password": "admin"}

        Success response::

            {
                "success": true,
                "data": {
                    "token": "...",
                    "token_type": "Bearer",
                    "user": {"id": 2, "name": "...", "login": "..."}
                }
            }
        """
        data = auth_service.authenticate_and_issue_token()
        return success_response(data)
