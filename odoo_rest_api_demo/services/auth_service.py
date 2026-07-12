# -*- coding: utf-8 -*-
"""Authentication business logic."""

from __future__ import annotations

import logging
from typing import Any

from odoo.exceptions import AccessDenied
from odoo.http import request

from ..utils.exceptions import AuthenticationError
from ..utils.validators import get_json_body, require_fields

_logger = logging.getLogger(__name__)


def authenticate_and_issue_token() -> dict[str, Any]:
    """Validate login credentials and issue a Bearer token.

    Expected JSON body::

        {"login": "...", "password": "..."}

    Returns:
        Dict with ``token``, ``token_type``, and ``user`` metadata.

    Raises:
        ValidationError: Missing or invalid payload.
        AuthenticationError: Bad credentials or inactive user.
    """
    payload = get_json_body()
    require_fields(payload, "login", "password")

    login = str(payload["login"]).strip()
    password = str(payload["password"])

    db_name = request.db
    if not db_name:
        raise AuthenticationError("No database selected for this request.")

    credential = {
        "login": login,
        "password": password,
        "type": "password",
    }
    try:
        auth_info = request.session.authenticate(db_name, credential)
    except AccessDenied:
        _logger.warning("Login failed for login=%s (AccessDenied)", login)
        raise AuthenticationError("Invalid login or password.") from None
    except Exception:
        _logger.warning(
            "Login failed for login=%s (exception during authenticate)",
            login,
            exc_info=True,
        )
        raise AuthenticationError("Invalid login or password.") from None

    uid = auth_info.get("uid") if isinstance(auth_info, dict) else auth_info
    if not uid:
        _logger.warning("Login failed for login=%s (no uid)", login)
        raise AuthenticationError("Invalid login or password.")

    user = request.env["res.users"].sudo().browse(uid)
    if not user.exists() or not user.active:
        raise AuthenticationError("User account is inactive.")

    token_rec = request.env["api.demo.token"].create_for_user(user)

    _logger.info("Issued API token id=%s for user_id=%s", token_rec.id, user.id)
    return {
        "token": token_rec.token,
        "token_type": "Bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "login": user.login,
        },
    }
