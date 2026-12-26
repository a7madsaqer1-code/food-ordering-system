"""
menu_page.py
------------
Boundary class MenuPage (Browse Menu, Section 2.3.2). No login is needed.
"""

from boundary.view import categoryIcon, e, htmlResponse, messageBox, money, renderPage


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
        if user is None:
            action = '<a class="button light" href="/login">Log in to order</a>'
        elif user["role"] == "Customer":
            action = '<a class="button light" href="/order">Start your order</a>'
        else:
            action = ""
        parts = ['<section class="hero"><div><h1>Fresh food, delivered to your door</h1>'
                 '<p>Browse our menu, order in a few taps, and follow your order until it arrives.</p>'
                 '%s</div></section>' % action]
        # quick links to each category
        parts.append('<nav class="chips">%s</nav>' % "".join(
            '<a href="#cat-%d">%s%s</a>' % (i, categoryIcon(c), e(c))
            for i, c in enumerate(categorizedMenu)))
        for i, (category, items) in enumerate(categorizedMenu.items()):
            parts.append('<h2 id="cat-%d" class="category-title">%s%s</h2><div class="cards">'
                         % (i, categoryIcon(category), e(category)))
            for item in items:
                parts.append(
                    '<div class="card"><div class="card-icon">%s</div><div class="card-body">'
                    '<h3>%s</h3><p>%s</p><span class="price">%s</span></div></div>'
                    % (categoryIcon(category), e(item.name), e(item.description), money(item.price)))
            parts.append("</div>")
        return htmlResponse(renderPage("Menu", "".join(parts), user))
