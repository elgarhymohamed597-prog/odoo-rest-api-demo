# -*- coding: utf-8 -*-
"""API Bearer Token model.

Stores authentication tokens issued by ``POST /api/v1/auth/login``.
Only system administrators can manage records via the backend UI.
"""

from __future__ import annotations

import logging
import secrets
from typing import Optional

from odoo import api, fields, models

_logger = logging.getLogger(__name__)

TOKEN_BYTE_LENGTH = 32


class ApiDemoToken(models.Model):
    """Bearer token used to authenticate REST API requests."""

    _name = "api.demo.token"
    _description = "API Demo Bearer Token"
    _order = "create_date desc"
    _rec_name = "name"

    name = fields.Char(
        string="Name",
        required=True,
        help="Human-readable label for this token (e.g. user login or client name).",
    )
    token = fields.Char(
        string="Token",
        required=True,
        index=True,
        copy=False,
        default=lambda self: self._generate_token(),
        help="Secret Bearer token value. Treat as a password.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        help="Inactive tokens are rejected by the API.",
    )
    user_id = fields.Many2one(
        comodel_name="res.users",
        string="User",
        required=True,
        ondelete="cascade",
        index=True,
        help="Odoo user associated with this token.",
    )
    last_used_at = fields.Datetime(
        string="Last Used",
        readonly=True,
        help="Timestamp of the most recent successful API request using this token.",
    )

    _sql_constraints = [
        (
            "token_uniq",
            "UNIQUE(token)",
            "Token values must be unique.",
        ),
    ]

    @api.model
    def _generate_token(self) -> str:
        """Return a cryptographically secure hex token."""
        return secrets.token_hex(TOKEN_BYTE_LENGTH)

    @api.model
    def create_for_user(self, user: models.Model, name: Optional[str] = None) -> "ApiDemoToken":
        """Create and return a new active token for *user*.

        Args:
            user: ``res.users`` record.
            name: Optional display name; defaults to the user's login.

        Returns:
            Newly created ``api.demo.token`` record.
        """
        token_name = name or f"API Token — {user.login}"
        record = self.sudo().create(
            {
                "name": token_name,
                "user_id": user.id,
                "token": self._generate_token(),
                "active": True,
            }
        )
        _logger.info(
            "Created API token id=%s for user_id=%s (login=%s)",
            record.id,
            user.id,
            user.login,
        )
        return record

    @api.model
    def find_active_by_token(self, raw_token: str) -> "ApiDemoToken":
        """Look up an active token by its secret value.

        Args:
            raw_token: Bearer token string from the Authorization header.

        Returns:
            Matching ``api.demo.token`` recordset (empty if not found).
        """
        if not raw_token:
            return self.browse()
        return self.sudo().search(
            [
                ("token", "=", raw_token),
                ("active", "=", True),
            ],
            limit=1,
        )

    def mark_used(self) -> None:
        """Update ``last_used_at`` after a successful authenticated request."""
        self.sudo().write({"last_used_at": fields.Datetime.now()})
