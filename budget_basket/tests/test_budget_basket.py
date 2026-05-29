"""
tests/test_budget_basket.py
Unit tests for Budget Basket core modules.
Run: python -m pytest tests/ -v
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.db_manager import (
    initialize_db, register_user, login_user,
    add_product, get_product_by_id, update_product,
    delete_product, record_price, get_price_history,
)
from src.scraper import detect_platform, _parse_price, compare_prices


# ── Helpers ───────────────────────────────────────────────────────────────────
TEST_DB = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "budget_basket.db")


class TestDatabase(unittest.TestCase):

    def setUp(self):
        initialize_db()

    # --- User registration / login ---
    def test_register_new_user(self):
        result = register_user("testuser99", "test99@mail.com", "Test", "User", "pass123")
        self.assertTrue(result["success"])

    def test_register_duplicate_username(self):
        register_user("dup_user", "unique1@mail.com", "A", "B", "x")
        result = register_user("dup_user", "unique2@mail.com", "C", "D", "y")
        self.assertFalse(result["success"])

    def test_login_valid(self):
        register_user("login_test", "login@mail.com", "L", "T", "secret")
        result = login_user("login_test", "secret")
        self.assertTrue(result["success"])
        self.assertIn("user", result)

    def test_login_wrong_password(self):
        register_user("login_wp", "wp@mail.com", "W", "P", "correct")
        result = login_user("login_wp", "wrong")
        self.assertFalse(result["success"])

    # --- Product CRUD ---
    def test_add_product(self):
        result = add_product("TST001", "Test Phone", "http://test.com",
                             "cls1", "cls2", 9999, "t@t.com", "", "admin")
        self.assertTrue(result["success"])

    def test_add_duplicate_product(self):
        add_product("DUP001", "Dupe", "http://d.com", "", "", 100, "", "", "admin")
        result = add_product("DUP001", "Dupe2", "http://d2.com", "", "", 200, "", "", "admin")
        self.assertFalse(result["success"])

    def test_get_product_by_id(self):
        add_product("GET001", "Get Test", "http://g.com", "", "", 500, "", "", "admin")
        p = get_product_by_id("GET001")
        self.assertIsNotNone(p)
        self.assertEqual(p["name"], "Get Test")

    def test_update_product(self):
        add_product("UPD001", "Old Name", "", "", "", 100, "", "", "admin")
        result = update_product("UPD001", "New Name", "", "", "", 200, "", "")
        self.assertTrue(result["success"])
        p = get_product_by_id("UPD001")
        self.assertEqual(p["name"], "New Name")

    def test_delete_product(self):
        add_product("DEL001", "Delete Me", "", "", "", 100, "", "", "admin")
        result = delete_product("DEL001")
        self.assertTrue(result["success"])
        self.assertIsNone(get_product_by_id("DEL001"))

    # --- Price history ---
    def test_price_history(self):
        add_product("PH001", "History Test", "", "", "", 500, "", "", "admin")
        record_price("PH001", "Flipkart", 450.0)
        record_price("PH001", "Amazon", 430.0)
        history = get_price_history("PH001")
        self.assertGreaterEqual(len(history), 2)


class TestScraper(unittest.TestCase):

    def test_detect_flipkart(self):
        self.assertEqual(detect_platform("https://www.flipkart.com/product/p/abc"), "flipkart")

    def test_detect_amazon(self):
        self.assertEqual(detect_platform("https://www.amazon.in/dp/B0ABCDEF"), "amazon")

    def test_detect_croma(self):
        self.assertEqual(detect_platform("https://www.croma.com/product"), "croma")

    def test_detect_unknown(self):
        self.assertEqual(detect_platform("https://www.someother.com/item"), "unknown")

    def test_parse_price_rupee(self):
        self.assertEqual(_parse_price("₹1,29,999"), 129999.0)

    def test_parse_price_plain(self):
        self.assertEqual(_parse_price("45000"), 45000.0)

    def test_parse_price_with_comma(self):
        self.assertEqual(_parse_price("12,500.50"), 12500.50)

    def test_compare_prices_empty(self):
        result = compare_prices([])
        self.assertEqual(result, [])

    def test_compare_prices_invalid_url(self):
        result = compare_prices(["https://www.unknown-site.com/item"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["platform"], "Unknown")


if __name__ == "__main__":
    unittest.main(verbosity=2)
