# -*- coding: utf-8 -*-
"""Tests for the ``api.demo.token`` model."""

from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "odoo_rest_api_starter")
class TestApiDemoToken(TransactionCase):
    """Verify token generation and lookup helpers."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Token = cls.env["api.demo.token"]
        cls.user = cls.env.ref("base.user_admin")

    def test_generate_token_is_hex_and_unique(self):
        token_a = self.Token._generate_token()
        token_b = self.Token._generate_token()
        self.assertEqual(len(token_a), 64)  # 32 bytes → 64 hex chars
        self.assertNotEqual(token_a, token_b)

    def test_create_for_user(self):
        record = self.Token.create_for_user(self.user)
        self.assertTrue(record.active)
        self.assertEqual(record.user_id, self.user)
        self.assertTrue(record.token)

    def test_find_active_by_token(self):
        record = self.Token.create_for_user(self.user)
        found = self.Token.find_active_by_token(record.token)
        self.assertEqual(found, record)

        record.active = False
        missing = self.Token.find_active_by_token(record.token)
        self.assertFalse(missing)
