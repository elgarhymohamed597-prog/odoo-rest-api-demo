# -*- coding: utf-8 -*-
"""Bind the Odoo database from the ``X-Odoo-Database`` request header.

Odoo 18 resolves the database before routing. Query-string ``?db=`` is no longer
enough for multi-DB setups. This patch makes API clients send:

    X-Odoo-Database: your_database_name

Apply via ``post_load()`` (recommended with ``server_wide_modules``) and also on
normal module import so existing workers pick it up after the module is loaded.
"""

from __future__ import annotations

import logging

_logger = logging.getLogger(__name__)

DB_HEADER = "X-Odoo-Database"
_PATCH_ATTR = "_odoo_rest_api_db_header_patched"


def _extract_db_from_headers(httprequest) -> str | None:
    """Return a cleaned database name from known headers, if present."""
    raw = httprequest.headers.get(DB_HEADER) or httprequest.headers.get("X-Odoo-Db")
    if not raw:
        return None
    value = raw.strip()
    return value or None


def patch_request_db_header() -> None:
    """Patch ``Request._get_session_and_dbname`` to honour ``X-Odoo-Database``."""
    from odoo.http import Request, db_filter

    if getattr(Request, _PATCH_ATTR, False):
        return

    original = Request._get_session_and_dbname

    def _get_session_and_dbname(self):
        session, dbname = original(self)
        header_db = _extract_db_from_headers(self.httprequest)
        if not header_db:
            return session, dbname

        host = self.httprequest.environ.get("HTTP_HOST", "")
        if header_db not in db_filter([header_db], host=host):
            _logger.warning(
                "Ignoring invalid %s header value %r (dbfilter rejected it).",
                DB_HEADER,
                header_db,
            )
            return session, dbname

        if session.db != header_db:
            session.db = header_db
        return session, header_db

    Request._get_session_and_dbname = _get_session_and_dbname
    setattr(Request, _PATCH_ATTR, True)
    _logger.info(
        "REST API database binding enabled via %s request header.",
        DB_HEADER,
    )
