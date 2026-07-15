# -*- coding: utf-8 -*-
"""HTTP-level tests for REST API endpoints."""

import json

from odoo.tests import tagged
from odoo.tests.common import HttpCase


@tagged("post_install", "-at_install", "odoo_rest_api_starter")
class TestApiEndpoints(HttpCase):
    """Exercise login and authenticated product listing."""

    def _db_headers(self, extra: dict | None = None) -> dict:
        headers = {"X-Odoo-Database": self.env.cr.dbname}
        if extra:
            headers.update(extra)
        return headers

    def _post_json(self, path: str, payload: dict, headers: dict | None = None):
        hdrs = self._db_headers({"Content-Type": "application/json"})
        if headers:
            hdrs.update(headers)
        return self.url_open(
            path,
            data=json.dumps(payload),
            headers=hdrs,
        )

    def _get_json(self, path: str, headers: dict | None = None):
        return self.url_open(
            path,
            headers=self._db_headers(headers),
        )

    def test_login_validation_error(self):
        response = self._post_json("/api/v1/auth/login", {})
        self.assertEqual(response.status_code, 400)
        body = response.json()
        self.assertFalse(body["success"])
        self.assertIn("message", body)

    def test_login_and_list_products(self):
        # Default admin password in test DB is typically admin / admin
        # but may vary; use the admin user credentials from the environment.
        admin = self.env.ref("base.user_admin")
        # Ensure we know a password: reset for the test.
        admin.password = "admin"

        login_resp = self._post_json(
            "/api/v1/auth/login",
            {"login": admin.login, "password": "admin"},
        )
        self.assertEqual(login_resp.status_code, 200, login_resp.text)
        login_body = login_resp.json()
        self.assertTrue(login_body["success"])
        token = login_body["data"]["token"]
        self.assertTrue(token)

        products_resp = self._get_json(
            "/api/v1/products",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(products_resp.status_code, 200, products_resp.text)
        products_body = products_resp.json()
        self.assertTrue(products_body["success"])
        self.assertIn("items", products_body["data"])

    def test_products_without_token(self):
        response = self._get_json("/api/v1/products")
        self.assertEqual(response.status_code, 401)
        body = response.json()
        self.assertFalse(body["success"])

    def test_products_with_invalid_token(self):
        response = self._get_json(
            "/api/v1/products",
            headers={"Authorization": "Bearer totally-invalid-token"},
        )
        self.assertEqual(response.status_code, 401)
        body = response.json()
        self.assertFalse(body["success"])
