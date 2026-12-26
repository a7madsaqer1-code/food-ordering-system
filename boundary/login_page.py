"""
login_page.py
-------------
Boundary class LoginPage (User Login, Section 2.3.1).
"""

from boundary.view import e, fill, htmlResponse, loadTemplate, messageBox, renderPage


class LoginPage:
    """Shows the login form and sends the entered credentials to AuthController."""

    def __init__(self, authController):
        self.authController = authController

    def openLoginPage(self):
        """The user opens the Login page (sequence step 1)."""
        return self.displayLoginForm()

    def displayLoginForm(self, errorMessage="", email=""):
        """Show the form that asks for email and password (step 2)."""
        content = fill(loadTemplate("login.html"), {
            "message": messageBox(errorMessage, isError=True), "email": e(email)})
        return htmlResponse(renderPage("Login", content))

    def enterCredentials(self, email, password):
        """Receive the submitted email and password (step 3) and check them (step 4)."""
        result = self.authController.authenticateUser(email, password)
        if not result["success"]:                 # alternative flows 1 and 2
            return self.displayLoginForm(result["message"], email or "")
        cookie = "sessionId=%s; HttpOnly; SameSite=Strict; Path=/" % result["sessionId"]
        return {"status": 303,
                "headers": [("Location", self.redirectToDashboard(result["role"])),
                            ("Set-Cookie", cookie)],
                "body": ""}

    def redirectToDashboard(self, role):
        """Return the start page of the user's role (step 9)."""
        return "/manager/orders" if role == "Restaurant Manager" else "/order"
