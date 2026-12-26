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


# ---------- small visual helpers (icons and the order progress bar) ----------

# Simple line icons (inline SVG) chosen by keywords in the category name.
_ICONS = {
    "sandwich": '<path d="M3 11h18M4 11l1.5-4h13L20 11M4 15h16l-1 3H5z"/>',
    "main":     '<path d="M3 13a9 9 0 0 1 18 0zM2 17h20M12 4v-1"/>',
    "salad":    '<path d="M3 11h18a9 9 0 0 1-18 0zM8 8c0-2 2-4 4-4M13 7c1-2 4-2 5-1"/>',
    "drink":    '<path d="M7 3h10l-1.5 18h-7zM6 8h12"/>',
    "dessert":  '<path d="M4 20h16M6 20v-6h12v6M12 14V9M9 9h6M12 6v0"/>',
    "default":  '<path d="M4 12h16M12 4v16" />',
}


def categoryIcon(category):
    """Return a small SVG icon that matches the category name."""
    name = category.lower()
    key = ("sandwich" if "sandwich" in name or "burger" in name else
           "main" if "main" in name or "dish" in name else
           "salad" if "salad" in name or "starter" in name else
           "drink" if "drink" in name or "juice" in name else
           "dessert" if "dessert" in name or "sweet" in name else "default")
    return ('<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % _ICONS[key])


def statusProgress(status, orderId, flow):
    """Return a progress bar with one step per status in flow (OrderController.STATUS_FLOW)."""
    current = flow.index(status) if status in flow else 0
    steps = "".join(
        '<li class="%s">%s</li>' % ("done" if i <= current else "", e(name))
        for i, name in enumerate(flow))
    return '<ol class="progress" id="progress-%d" data-step="%d">%s</ol>' % (orderId, current, steps)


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
