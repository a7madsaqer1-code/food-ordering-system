"""
view.py
-------
Small helper functions shared by the page classes of the boundary package:
loading HTML templates, escaping user data, and building HTTP responses.

A response is a plain dictionary: {"status": int, "headers": [(name, value)], "body": str}.
app.py sends it to the browser.
"""

import html
import json
import os

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "templates")
CURRENCY = "\u20aa"   # Israeli new shekel sign


def e(value):
    """Escape a value before it is placed in HTML (prevents XSS)."""
    return html.escape(str(value), quote=True)


def money(amount):
    """Format an amount of money, for example 25.5 -> '₪25.50'."""
    return "%s%.2f" % (CURRENCY, float(amount))


def loadTemplate(name):
    """Read an HTML template file from the templates folder."""
    with open(os.path.join(TEMPLATE_DIR, name), encoding="utf-8") as file:
        return file.read()


def fill(template, values):
    """Replace every {{key}} in the template with its value.

    Values must already be safe HTML (escaped with e() where needed).
    """
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    return template


def navigation(user):
    """Build the menu bar links according to the role of the logged-in user."""
    if user is None:
        links = [("/menu", "Menu"), ("/login", "Login")]
    elif user["role"] == "Restaurant Manager":
        links = [("/manager/menu", "Manage Menu"), ("/manager/orders", "Manage Orders"),
                 ("/logout", "Logout (%s)" % user["fullName"])]
    else:
        links = [("/menu", "Menu"), ("/order", "Place Order"), ("/tracking", "My Orders"),
                 ("/logout", "Logout (%s)" % user["fullName"])]
    return "".join('<a href="%s">%s</a>' % (e(url), e(text)) for url, text in links)


def messageBox(message, isError=False):
    """Return an HTML message box, or an empty string if there is no message."""
    if not message:
        return ""
    return '<div class="message %s">%s</div>' % ("error" if isError else "success", e(message))


def renderPage(title, content, user=None, script=""):
    """Put the page content inside the common layout template."""
    return fill(loadTemplate("layout.html"), {
        "title": e(title), "nav": navigation(user), "content": content, "script": script})


def htmlResponse(body, status=200):
    return {"status": status, "headers": [("Content-Type", "text/html; charset=utf-8")],
            "body": body}


def jsonResponse(data, status=200):
    return {"status": status, "headers": [("Content-Type", "application/json")],
            "body": json.dumps(data)}


def redirectResponse(url, cookie=None):
    headers = [("Location", url)]
    if cookie:
        headers.append(("Set-Cookie", cookie))
    return {"status": 303, "headers": headers, "body": ""}
