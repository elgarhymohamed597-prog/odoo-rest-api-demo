# -*- coding: utf-8 -*-
"""Unified JSON response builders for the REST API.

Success envelope::

    {"success": true, "data": {...}}

Error envelope::

    {"success": false, "message": "..."}
"""

from __future__ import annotations

import json
from typing import Any, Mapping, Optional, Union

from odoo.http import Response

JsonDict = dict[str, Any]


def success_payload(data: Optional[Union[Mapping[str, Any], list, Any]] = None) -> JsonDict:
    """Build a success response body.

    Args:
        data: Payload to nest under ``data``. Defaults to an empty dict.

    Returns:
        Dict matching the unified success schema.
    """
    return {
        "success": True,
        "data": {} if data is None else data,
    }


def error_payload(message: str) -> JsonDict:
    """Build an error response body.

    Args:
        message: Human-readable error description.

    Returns:
        Dict matching the unified error schema.
    """
    return {
        "success": False,
        "message": message or "An unexpected error occurred.",
    }


def json_response(
    payload: Mapping[str, Any],
    status: int = 200,
) -> Response:
    """Serialize *payload* as a JSON HTTP response.

    Args:
        payload: Response body (already shaped via ``success_payload`` / ``error_payload``).
        status: HTTP status code.

    Returns:
        Odoo ``Response`` with ``Content-Type: application/json``.
    """
    body = json.dumps(payload, default=str, ensure_ascii=False)
    return Response(
        body,
        status=status,
        headers=[("Content-Type", "application/json; charset=utf-8")],
    )


def success_response(
    data: Optional[Union[Mapping[str, Any], list, Any]] = None,
    status: int = 200,
) -> Response:
    """Shortcut: success envelope + JSON HTTP response."""
    return json_response(success_payload(data), status=status)


def error_response(message: str, status: int = 400) -> Response:
    """Shortcut: error envelope + JSON HTTP response."""
    return json_response(error_payload(message), status=status)
