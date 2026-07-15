# -*- coding: utf-8 -*-
"""Controller decorators: logging, error handling, and Bearer auth."""

from __future__ import annotations

import functools
import logging
import time
from typing import Any, Callable, TypeVar

from odoo.http import request

from .exceptions import ApiError, AuthenticationError
from .response import error_response
from .validators import extract_bearer_token

_logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


def _log_request(endpoint: str, status: int, elapsed_ms: float, extra: str = "") -> None:
    """Emit a structured access-log line for an API call."""
    remote = request.httprequest.remote_addr if request else "-"
    method = request.httprequest.method if request else "-"
    path = request.httprequest.path if request else endpoint
    message = (
        "API %s %s status=%s duration_ms=%.1f remote=%s%s"
        % (method, path, status, elapsed_ms, remote, f" {extra}" if extra else "")
    )
    if status >= 500:
        _logger.error(message)
    elif status >= 400:
        _logger.warning(message)
    else:
        _logger.info(message)


def api_endpoint(func: F) -> F:
    """Wrap a controller method with logging and unified error handling.

    Catches ``ApiError`` subclasses and unexpected exceptions, returning the
    standard JSON error envelope. Always logs the request outcome.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        started = time.perf_counter()
        status = 200
        try:
            result = func(*args, **kwargs)
            status = (
                getattr(result, "status_code", None)
                or getattr(result, "status", 200)
            )
            return result
        except ApiError as exc:
            status = exc.http_status
            _logger.debug("API business error: %s", exc.message)
            return error_response(exc.message, status=status)
        except Exception:
            status = 500
            _logger.exception("Unhandled API exception on %s", func.__name__)
            return error_response("Internal server error.", status=status)
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            _log_request(func.__name__, status, elapsed_ms)

    return wrapper  # type: ignore[return-value]


def require_bearer_auth(func: F) -> F:
    """Authenticate the request via Bearer token before invoking *func*.

    On success, binds the following attributes on ``request``:

    * ``request.api_token`` — ``api.demo.token`` record
    * ``request.api_user``  — related ``res.users`` record

    Must be applied **inside** (below) ``@api_endpoint`` so auth errors are
    converted to JSON::

        @http.route(...)
        @api_endpoint
        @require_bearer_auth
        def my_route(self):
            ...
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        env = request.env
        raw_token = extract_bearer_token()
        token_rec = env["api.demo.token"].find_active_by_token(raw_token)

        if not token_rec:
            raise AuthenticationError("Invalid or inactive Bearer token.")

        user = token_rec.user_id
        if not user or not user.active:
            raise AuthenticationError("Token user is inactive or missing.")

        token_rec.mark_used()
        request.api_token = token_rec
        request.api_user = user
        _logger.debug(
            "Authenticated API user_id=%s token_id=%s",
            user.id,
            token_rec.id,
        )
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]
