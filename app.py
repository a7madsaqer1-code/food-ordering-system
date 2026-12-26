"""
app.py
------
Entry point of the Food Ordering System.

Run:   python app.py
Open:  http://127.0.0.1:8000

The web server is Python's built-in http.server module (no framework).
RequestHandler receives each HTTP request, checks the session and the role,
and passes the request to the right page class of the boundary package.
"""

import os
import sys
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from boundary.login_page import LoginPage
from boundary.menu_management_page import MenuManagementPage
from boundary.menu_page import MenuPage
from boundary.order_management_page import OrderManagementPage
from boundary.order_page import OrderPage
from boundary.order_tracking_page import OrderTrackingPage
from boundary.view import htmlResponse, messageBox, redirectResponse, renderPage
from control.auth_controller import AuthController
from control.menu_controller import MenuController
from control.order_controller import OrderController
from entity.database import initializeDatabase
from entity.menu_item import MenuItem
from entity.user import User

HOST, PORT = "127.0.0.1", 8000
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_FILES = {"/static/style.css": "text/css; charset=utf-8",
                "/static/app.js": "application/javascript; charset=utf-8"}
MAX_BODY_BYTES = 100_000

CUSTOMER, MANAGER = User.ROLE_CUSTOMER, User.ROLE_MANAGER

# ---------- one object of each control and boundary class ----------
authController = AuthController()
menuController = MenuController()
orderController = OrderController()

loginPage = LoginPage(authController)
menuPage = MenuPage(menuController)
orderPage = OrderPage(orderController, menuController)
orderTrackingPage = OrderTrackingPage(orderController)
menuManagementPage = MenuManagementPage(menuController)
orderManagementPage = OrderManagementPage(orderController)


def seedDatabase():
    """Insert demo users and menu items the first time the system runs."""
    for name, email, password, role in [
            ("Ahmad Customer", "customer@example.com", "Customer@123", CUSTOMER),
            ("Sara Customer", "sara@example.com", "Customer@123", CUSTOMER),
            ("Restaurant Manager", "manager@example.com", "Manager@123", MANAGER)]:
        salt = AuthController.createSalt()
        User.insertUser(name, email, AuthController.hashPassword(password, salt), salt, role)
    for name, description, price, category in [
            ("Chicken Shawarma", "Grilled chicken with garlic sauce in saj bread", 15, "Sandwiches"),
            ("Falafel Sandwich", "Falafel, salad and tahini in pita bread", 6, "Sandwiches"),
            ("Beef Burger", "Beef patty, cheese, lettuce and tomato", 25, "Sandwiches"),
            ("Maqluba", "Rice, chicken and fried vegetables", 35, "Main Dishes"),
            ("Musakhan", "Taboon bread with chicken, onion and sumac", 40, "Main Dishes"),
            ("Fattoush Salad", "Fresh vegetables with fried bread", 12, "Salads"),
            ("Lemon Mint Juice", "Fresh lemon juice with mint", 8, "Drinks"),
            ("Kunafa", "Hot kunafa with Nabulsi cheese", 18, "Desserts")]:
        MenuItem.insertItem({"name": name, "description": description, "price": price,
                             "category": category, "isAvailable": True})


def toInt(value):
    """Convert form text to int; return None if it is not a number."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


class RequestHandler(BaseHTTPRequestHandler):
    """Routes every HTTP request to the matching page class."""

    # ---------- helpers ----------
    def currentSession(self):
        """Return (sessionId, user) from the session cookie, or (None, None)."""
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        sessionId = cookie["sessionId"].value if "sessionId" in cookie else None
        user = authController.getSessionUser(sessionId) if sessionId else None
        return sessionId, user

    def readForm(self):
        """Read a submitted form as {field: value} (first value of each field)."""
        length = min(int(self.headers.get("Content-Length", 0) or 0), MAX_BODY_BYTES)
        body = self.rfile.read(length).decode("utf-8", errors="replace")
        return {key: values[0] for key, values in parse_qs(body).items()}

    def send(self, response):
        """Send a response dictionary built by a page class."""
        body = response["body"].encode("utf-8")
        self.send_response(response["status"])
        for name, value in response["headers"]:
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def requireRole(self, user, role):
        """Role-based access (Section 2.5): send a redirect or 403 and return False if not allowed."""
        if user is None:
            self.send(redirectResponse("/login"))
            return False
        if user["role"] != role:
            content = "<h1>Access denied</h1>" + messageBox(
                "You do not have permission to open this page.", isError=True)
            self.send(htmlResponse(renderPage("Access denied", content, user), 403))
            return False
        return True

    def notFound(self, user):
        self.send(htmlResponse(renderPage("Not found", "<h1>Page not found</h1>", user), 404))

    # ---------- GET requests ----------
    def do_GET(self):
        path = urlparse(self.path).path
        sessionId, user = self.currentSession()

        if path in STATIC_FILES:
            with open(os.path.join(BASE_DIR, path.lstrip("/")), encoding="utf-8") as file:
                self.send({"status": 200, "headers": [("Content-Type", STATIC_FILES[path])],
                           "body": file.read()})
        elif path in ("/", "/menu"):
            self.send(menuPage.openMenuPage(user))
        elif path == "/login":
            self.send(loginPage.openLoginPage())
        elif path == "/logout":
            authController.logout(sessionId)
            self.send(redirectResponse("/menu", "sessionId=; Max-Age=0; Path=/"))
        elif path == "/order":
            if self.requireRole(user, CUSTOMER):
                self.send(orderPage.openOrderPage(user))
        elif path == "/tracking":
            if self.requireRole(user, CUSTOMER):
                self.send(orderTrackingPage.openOrderTrackingPage(user))
        elif path == "/api/order-status":
            if self.requireRole(user, CUSTOMER):
                self.send(orderTrackingPage.refreshOrderStatus(user))
        elif path == "/manager/menu":
            if self.requireRole(user, MANAGER):
                self.send(menuManagementPage.openMenuManagementPage(user))
        elif path == "/manager/orders":
            if self.requireRole(user, MANAGER):
                self.send(orderManagementPage.openOrderManagementPage(user))
        else:
            self.notFound(user)

    # ---------- POST requests (form submissions) ----------
    def do_POST(self):
        path = urlparse(self.path).path
        sessionId, user = self.currentSession()
        form = self.readForm()

        if path == "/login":
            self.send(loginPage.enterCredentials(form.get("email"), form.get("password")))
        elif path == "/order":
            if self.requireRole(user, CUSTOMER):
                itemsList = orderPage.selectItemsAndQuantities(form)
                self.send(orderPage.submitOrder(user, itemsList, form.get("deliveryAddress")))
        elif path == "/manager/menu/add":
            if self.requireRole(user, MANAGER):
                self.send(menuManagementPage.addMenuItem(
                    user, form.get("name"), form.get("description"), form.get("price"),
                    form.get("category"), "isAvailable" in form))
        elif path == "/manager/menu/update":
            if self.requireRole(user, MANAGER):
                itemData = dict(form, isAvailable="isAvailable" in form)
                self.send(menuManagementPage.updateMenuItem(user, toInt(form.get("itemId")), itemData))
        elif path == "/manager/menu/delete":
            if self.requireRole(user, MANAGER):
                self.send(menuManagementPage.deleteMenuItem(user, toInt(form.get("itemId"))))
        elif path == "/manager/orders/status":
            if self.requireRole(user, MANAGER):
                self.send(orderManagementPage.selectNewStatus(
                    user, toInt(form.get("orderId")), form.get("newStatus")))
        else:
            self.notFound(user)

    def log_message(self, format, *args):
        """Print one short line per request in the terminal."""
        sys.stdout.write("%s %s\n" % (self.command, self.path))


def main():
    initializeDatabase(seedDatabase)
    server = ThreadingHTTPServer((HOST, PORT), RequestHandler)
    print("Food Ordering System is running on http://%s:%d  (press Ctrl+C to stop)" % (HOST, PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
