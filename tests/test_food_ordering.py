"""
test_food_ordering.py
---------------------
Automated tests of the Food Ordering System (Python's built-in unittest module).

Run from the project folder:   python -m unittest discover -v tests

Every test uses a fresh temporary database, so the real food_ordering.db is never touched.
The test numbers (TC-xx) match the test-case table in Chapter 4 of the report.
"""

import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.parse import urlencode

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app                                                    # noqa: E402
from control.auth_controller import AuthController           # noqa: E402
from control.menu_controller import MenuController           # noqa: E402
from control.order_controller import OrderController         # noqa: E402
from entity import database                                   # noqa: E402
from entity.database import getConnection, initializeDatabase  # noqa: E402
from entity.menu_item import MenuItem                         # noqa: E402
from entity.user import User                                  # noqa: E402


class DatabaseTestCase(unittest.TestCase):
    """Creates a new seeded database in a temporary folder before each test."""

    def setUp(self):
        self.tempDir = tempfile.TemporaryDirectory()
        database.DB_PATH = os.path.join(self.tempDir.name, "test.db")
        initializeDatabase(app.seedDatabase)
        self.customerId = User.findUserByEmail("customer@example.com").userId

    def tearDown(self):
        self.tempDir.cleanup()


# ======================= UNIT TESTS =======================

class AuthControllerTests(DatabaseTestCase):

    def setUp(self):
        super().setUp()
        self.auth = AuthController()

    def test_TC01_valid_customer_login(self):
        result = self.auth.authenticateUser("customer@example.com", "Customer@123")
        self.assertTrue(result["success"])
        self.assertEqual(result["role"], "Customer")
        self.assertIsNotNone(self.auth.getSessionUser(result["sessionId"]))

    def test_TC02_valid_manager_login(self):
        result = self.auth.authenticateUser("manager@example.com", "Manager@123")
        self.assertTrue(result["success"])
        self.assertEqual(result["role"], "Restaurant Manager")

    def test_TC03_empty_fields(self):
        result = self.auth.authenticateUser("", "")
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Email and password are required")

    def test_TC04_wrong_password(self):
        result = self.auth.authenticateUser("customer@example.com", "wrong")
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Invalid email or password")

    def test_TC05_sql_injection_is_rejected(self):
        result = self.auth.authenticateUser("' OR '1'='1", "' OR '1'='1")
        self.assertFalse(result["success"])

    def test_TC06_passwords_are_salted_hashes(self):
        user = User.findUserByEmail("customer@example.com")
        self.assertNotEqual(user.passwordHash, "Customer@123")
        other = User.findUserByEmail("sara@example.com")      # same password, other salt
        self.assertNotEqual(user.passwordHash, other.passwordHash)


class MenuControllerTests(DatabaseTestCase):

    def setUp(self):
        super().setUp()
        self.menu = MenuController()

    def test_TC07_menu_grouped_by_category(self):
        result = self.menu.loadMenu()
        self.assertTrue(result["success"])
        self.assertIn("Sandwiches", result["menu"])
        self.assertTrue(all(item.category == "Desserts" for item in result["menu"]["Desserts"]))

    def test_TC08_no_available_items(self):
        with getConnection() as connection:
            connection.execute("UPDATE menu_items SET is_available = 0")
        result = self.menu.loadMenu()
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "No menu items are currently available")

    def test_TC09_add_valid_item(self):
        result = self.menu.addItem({"name": "Hummus", "description": "Plate", "price": "9.5",
                                    "category": "Starters", "isAvailable": True})
        self.assertTrue(result["success"])
        self.assertIn("Hummus", [item.name for item in MenuItem.findAllItems()])

    def test_TC10_add_invalid_price(self):
        result = self.menu.addItem({"name": "Hummus", "description": "", "price": "-3",
                                    "category": "Starters", "isAvailable": True})
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Please fill in all required fields with valid values")

    def test_TC11_update_and_delete_item(self):
        item = MenuItem.findAllItems()[0]
        result = self.menu.updateItem(item.itemId, {"name": item.name, "description": item.description,
                                                    "price": "99", "category": item.category,
                                                    "isAvailable": False})
        self.assertTrue(result["success"])
        changed = [i for i in MenuItem.findAllItems() if i.itemId == item.itemId][0]
        self.assertEqual((changed.price, changed.isAvailable), (99, False))
        self.assertTrue(self.menu.deleteItem(item.itemId)["success"])
        self.assertNotIn(item.itemId, [i.itemId for i in MenuItem.findAllItems()])


class OrderControllerTests(DatabaseTestCase):

    def setUp(self):
        super().setUp()
        self.orders = OrderController()
        items = MenuItem.findAvailableItems()
        self.itemA, self.itemB = items[0], items[1]

    def placeOrder(self):
        return self.orders.createOrder(self.customerId,
                                       [{"itemId": self.itemA.itemId, "quantity": 2},
                                        {"itemId": self.itemB.itemId, "quantity": 1}],
                                       "Gaza, Al-Rimal Street")

    def test_TC12_place_valid_order(self):
        result = self.placeOrder()
        self.assertTrue(result["success"])
        self.assertEqual(result["totalAmount"], 2 * self.itemA.price + self.itemB.price)
        with getConnection() as connection:
            status = connection.execute("SELECT status FROM orders WHERE order_id = ?",
                                        (result["orderId"],)).fetchone()[0]
            lines = connection.execute("SELECT COUNT(*) FROM order_items WHERE order_id = ?",
                                       (result["orderId"],)).fetchone()[0]
        self.assertEqual((status, lines), ("Pending", 2))

    def test_TC13_order_without_items_or_address(self):
        result = self.orders.createOrder(self.customerId, [], "")
        self.assertFalse(result["success"])
        self.assertEqual(result["message"],
                         "Please select at least one item and enter a delivery address")

    def test_TC14_unavailable_item_saves_nothing(self):
        with getConnection() as connection:
            connection.execute("UPDATE menu_items SET is_available = 0 WHERE item_id = ?",
                               (self.itemB.itemId,))
        result = self.placeOrder()
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "One or more selected items are no longer available")
        with getConnection() as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 0)

    def test_TC15_track_orders(self):
        self.assertEqual(self.orders.getOrderStatus(self.customerId)["message"],
                         "You have not placed any orders yet")
        orderId = self.placeOrder()["orderId"]
        result = self.orders.getOrderStatus(self.customerId)
        self.assertTrue(result["success"])
        self.assertEqual(result["orders"][0]["orderId"], orderId)
        self.assertEqual(result["orders"][0]["status"], "Pending")

    def test_TC16_valid_status_sequence(self):
        orderId = self.placeOrder()["orderId"]
        for status in ["Preparing", "Out for Delivery", "Delivered"]:
            self.assertTrue(self.orders.updateOrderStatus(orderId, status)["success"])
        self.assertEqual(self.orders.getIncomingOrders()["message"], "There are no incoming orders")

    def test_TC17_invalid_status_change(self):
        orderId = self.placeOrder()["orderId"]
        result = self.orders.updateOrderStatus(orderId, "Delivered")        # skips two steps
        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Invalid status change")


# ======================= SYSTEM TESTS (through HTTP) =======================

class SystemTests(DatabaseTestCase):
    """Starts the real web server on a free port and sends HTTP requests to it."""

    def setUp(self):
        super().setUp()
        app.RequestHandler.log_message = lambda *args: None     # keep the test output clean
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.RequestHandler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        super().tearDown()

    def request(self, method, path, form=None, cookie=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        if cookie:
            headers["Cookie"] = cookie
        connection.request(method, path, urlencode(form) if form else None, headers)
        response = connection.getresponse()
        body = response.read().decode("utf-8")
        connection.close()
        return response, body

    def login(self, email, password):
        response, _ = self.request("POST", "/login", {"email": email, "password": password})
        return response, response.getheader("Set-Cookie", "").split(";")[0]

    def test_TC18_menu_page_without_login(self):
        response, body = self.request("GET", "/menu")
        self.assertEqual(response.status, 200)
        self.assertIn("Chicken Shawarma", body)

    def test_TC19_login_redirects_by_role(self):
        response, _ = self.login("customer@example.com", "Customer@123")
        self.assertEqual((response.status, response.getheader("Location")), (303, "/order"))
        response, _ = self.login("manager@example.com", "Manager@123")
        self.assertEqual(response.getheader("Location"), "/manager/orders")

    def test_TC20_role_based_access(self):
        response, _ = self.request("GET", "/order")                   # not logged in
        self.assertEqual(response.getheader("Location"), "/login")
        _, customerCookie = self.login("customer@example.com", "Customer@123")
        response, _ = self.request("GET", "/manager/menu", cookie=customerCookie)
        self.assertEqual(response.status, 403)

    def test_TC21_full_order_lifecycle(self):
        _, customerCookie = self.login("customer@example.com", "Customer@123")
        item = MenuItem.findAvailableItems()[0]
        response, body = self.request("POST", "/order",
                                      {"qty_%d" % item.itemId: "3", "deliveryAddress": "Gaza"},
                                      customerCookie)
        self.assertIn("Order Received", body)
        _, managerCookie = self.login("manager@example.com", "Manager@123")
        orderId = json.loads(self.request("GET", "/api/order-status",
                                          cookie=customerCookie)[1])[0]["orderId"]
        self.request("POST", "/manager/orders/status",
                     {"orderId": orderId, "newStatus": "Preparing"}, managerCookie)
        orders = json.loads(self.request("GET", "/api/order-status", cookie=customerCookie)[1])
        self.assertEqual(orders[0]["status"], "Preparing")

    def test_TC22_html_is_escaped(self):
        _, managerCookie = self.login("manager@example.com", "Manager@123")
        self.request("POST", "/manager/menu/add",
                     {"name": "<script>alert(1)</script>", "price": "5", "category": "Test",
                      "isAvailable": "on"}, managerCookie)
        _, body = self.request("GET", "/menu")
        self.assertNotIn("<script>alert(1)</script>", body)
        self.assertIn("&lt;script&gt;", body)


if __name__ == "__main__":
    unittest.main(verbosity=2)
