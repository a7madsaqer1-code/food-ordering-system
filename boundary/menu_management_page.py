"""
menu_management_page.py
-----------------------
Boundary class MenuManagementPage (Manage Menu Items, Section 2.3.5).
Only a Restaurant Manager can open it (checked in app.py).
"""

from boundary.view import e, htmlResponse, messageBox, money, renderPage


class MenuManagementPage:
    """Lets the restaurant manager add, update, and delete menu items."""

    def __init__(self, menuController):
        self.menuController = menuController

    def openMenuManagementPage(self, user):
        """The manager opens the Menu Management page (sequence step 1)."""
        menuItemsList = self.menuController.getAllMenuItems()          # steps 2-5
        return self.displayMenuItems(menuItemsList, user)

    def displayMenuItems(self, menuItemsList, user, message="", isError=False):
        """Show all items with edit and delete forms, and the add form (step 6)."""
        rows = []
        for item in menuItemsList:
            # The inputs are linked to the row's form with the HTML "form" attribute,
            # because a <form> element cannot wrap table cells.
            formId = "edit%d" % item.itemId
            rows.append(
                '<tr><td><input form="{f}" name="name" value="%s" required maxlength="100"></td>'
                '<td><input form="{f}" name="description" value="%s" maxlength="500"></td>'
                '<td><input form="{f}" name="price" type="number" step="0.01" min="0.01" value="%.2f" required></td>'
                '<td><input form="{f}" name="category" value="%s" required maxlength="50"></td>'
                '<td><input form="{f}" name="isAvailable" type="checkbox" %s></td>'
                '<td><form id="{f}" method="post" action="/manager/menu/update">'
                '<input type="hidden" name="itemId" value="%d">'
                '<button type="submit">Save</button></form></td>'
                '<td><form method="post" action="/manager/menu/delete" class="confirm-delete">'
                '<input type="hidden" name="itemId" value="%d">'
                '<button type="submit" class="danger">Delete</button></form></td></tr>'
                % (e(item.name), e(item.description), item.price, e(item.category),
                   "checked" if item.isAvailable else "", item.itemId, item.itemId))
            rows[-1] = rows[-1].replace("{f}", formId)
        content = (
            "<h1>Manage Menu Items</h1>" + messageBox(message, isError)
            + '<div class="panel"><h2>Add a new item</h2><form method="post" action="/manager/menu/add" class="inline">'
              '<input name="name" placeholder="Name" required maxlength="100">'
              '<input name="description" placeholder="Description" maxlength="500">'
              '<input name="price" type="number" step="0.01" min="0.01" placeholder="Price" required>'
              '<input name="category" placeholder="Category" required maxlength="50">'
              '<label class="check"><input name="isAvailable" type="checkbox" checked> Available</label>'
              '<button type="submit">Add Item</button></form></div>'
            + '<h2>Current menu (%d items)</h2>' % len(menuItemsList)
            + '<div class="table-wrap"><table class="manage"><tr><th>Name</th><th>Description</th><th>Price (%s)</th>'
              '<th>Category</th><th>Available</th><th></th><th></th></tr>' % money(0)[0]
            + "".join(rows) + "</table></div>")
        return htmlResponse(renderPage("Manage Menu", content, user,
                                       '<script src="/static/app.js"></script>'))

    def addMenuItem(self, user, name, description, price, category, isAvailable):
        """The manager submits a new item (step 7)."""
        operationResult = self.menuController.addItem(
            {"name": name, "description": description, "price": price,
             "category": category, "isAvailable": isAvailable})
        return self.displayUpdatedMenu(operationResult, user)

    def updateMenuItem(self, user, itemId, itemData):
        """The manager saves changes to an existing item (step 12)."""
        operationResult = self.menuController.updateItem(itemId, itemData)
        return self.displayUpdatedMenu(operationResult, user)

    def deleteMenuItem(self, user, itemId):
        """The manager deletes an item after confirming in the browser (step 17)."""
        operationResult = self.menuController.deleteItem(itemId)
        return self.displayUpdatedMenu(operationResult, user)

    def displayUpdatedMenu(self, operationResult, user):
        """Show the updated menu with a success or error message (step 22)."""
        return self.displayMenuItems(self.menuController.getAllMenuItems(), user,
                                     operationResult["message"], not operationResult["success"])
