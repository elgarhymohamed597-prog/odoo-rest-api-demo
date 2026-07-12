# -*- coding: utf-8 -*-
"""Request validation helpers for the REST API."""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

from odoo.http import request

from .exceptions import AuthenticationError, ValidationError

_logger = logging.getLogger(__name__)

BEARER_PREFIX = "Bearer "


def get_json_body() -> dict[str, Any]:
    """Parse and return the request JSON body.

    Raises:
        ValidationError: If the body is missing or not valid JSON / not an object.
    """
    raw = request.httprequest.data
    if not raw:
        raise ValidationError("Request body is required and must be valid JSON.")

    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        _logger.warning("Invalid JSON body: %s", exc)
        raise ValidationError("Request body must be valid JSON.") from exc

    if not isinstance(payload, dict):
        raise ValidationError("JSON body must be an object.")

    return payload


def require_fields(payload: dict[str, Any], *fields: str) -> None:
    """Ensure all *fields* are present and non-empty in *payload*.

    Raises:
        ValidationError: If any required field is missing or blank.
    """
    missing = [
        field
        for field in fields
        if field not in payload or payload[field] in (None, "")
    ]
    if missing:
        raise ValidationError(
            "Missing required field(s): %s." % ", ".join(missing)
        )


def extract_bearer_token() -> str:
    """Read the Bearer token from the ``Authorization`` header.

    Expected format::

        Authorization: Bearer <token>

    Raises:
        AuthenticationError: If the header is missing or malformed.
    """
    header = request.httprequest.headers.get("Authorization")
    if not header:
        raise AuthenticationError("Missing Authorization header.")

    if not header.startswith(BEARER_PREFIX):
        raise AuthenticationError(
            "Authorization header must use the Bearer scheme."
        )

    token = header[len(BEARER_PREFIX):].strip()
    if not token:
        raise AuthenticationError("Bearer token is empty.")

    return token


def optional_int(value: Any, field_name: str) -> Optional[int]:
    """Coerce *value* to ``int`` or return ``None`` if empty.

    Raises:
        ValidationError: If *value* is not a valid integer.
    """
    if value in (None, ""):
        return None
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"'{field_name}' must be an integer.") from exc


def optional_float(value: Any, field_name: str) -> Optional[float]:
    """Coerce *value* to ``float`` or return ``None`` if empty.

    Raises:
        ValidationError: If *value* is not a valid number.
    """
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"'{field_name}' must be a number.") from exc
