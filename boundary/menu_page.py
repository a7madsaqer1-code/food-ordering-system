"""
menu_page.py
------------
Boundary class MenuPage (Browse Menu, Section 2.3.2). No login is needed.
"""

from boundary.view import e, htmlResponse, messageBox, money, renderPage


class MenuPage:
    """Shows the food menu grouped by category."""

    def __init__(self, menuController):
        self.menuController = menuController

    def openMenuPage(self, user=None):
        """The visitor opens the Menu page (sequence step 1)."""
        result = self.menuController.loadMenu()               # step 2
        if not result["success"]:                             # alternative flows
            content = "<h1>Our Menu</h1>" + messageBox(result["message"], isError=True)
            return htmlResponse(renderPage("Menu", content, user))
        return self.displayMenuItems(result["menu"], user)

    def displayMenuItems(self, categorizedMenu, user=None):
        """Show every category with its items, descriptions, and prices (step 7)."""
        parts = ["<h1>Our Menu</h1>"]
        if user is None:
            parts.append('<p class="hint">Please <a href="/login">log in</a> to place an order.</p>')
        for category, items in categorizedMenu.items():
            parts.append('<h2>%s</h2><div class="cards">' % e(category))
            for item in items:
                parts.append('<div class="card"><h3>%s</h3><p>%s</p><span class="price">%s</span></div>'
                             % (e(item.name), e(item.description), money(item.price)))
            parts.append("</div>")
        return htmlResponse(renderPage("Menu", "".join(parts), user))
