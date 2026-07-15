# -*- coding: utf-8 -*-
"""Odoo REST API Starter Kit — entry point.

Loads models and HTTP controllers for the versioned JSON REST API.
"""

from . import http_db
from . import models
from . import controllers

# Apply as soon as this addon is imported into a registry.
http_db.patch_request_db_header()


def post_load():
    """Called at server start when listed in ``server_wide_modules``."""
    http_db.patch_request_db_header()
