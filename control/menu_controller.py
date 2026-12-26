"""
menu_controller.py
------------------
Control class MenuController: business logic of the menu
(Browse Menu, Section 2.3.2, and Manage Menu Items, Section 2.3.5).
"""

import sqlite3

from entity.menu_item import MenuItem


class MenuController:
    """Reads the menu for customers and changes it for the restaurant manager."""

    # ---------- Browse Menu ----------
    def loadMenu(self):
        """Return the available items grouped by category (sequence step 2).

        Returns {"success": True, "menu": {category: [MenuItem, ...]}}
        or {"success": False, "message"} for the alternative flows.
        """
        try:
            menuItemRecords = MenuItem.findAvailableItems()           # steps 3-4
        except sqlite3.Error:                                         # Alt. flow 2
            return {"success": False,
                    "message": "The menu is temporarily unavailable. Please try again later"}
        if not menuItemRecords:                                       # Alt. flow 1
            return {"success": False, "message": "No menu items are currently available"}
        return {"success": True, "menu": self.groupItemsByCategory(menuItemRecords)}

    def groupItemsByCategory(self, menuItemRecords):
        """Group a list of MenuItem objects by category (step 5)."""
        categorizedMenu = {}
        for item in menuItemRecords:
            categorizedMenu.setdefault(item.category, []).append(item)
        return categorizedMenu

    # ---------- Manage Menu Items ----------
    def getAllMenuItems(self):
        """Return every menu item for the management page (step 2)."""
        return MenuItem.findAllItems()

    def validateItemData(self, itemData):
        """Check and clean the form data of a menu item (steps 9 and 14).

        Returns (cleanData, None) if the data is valid,
        or (None, errorMessage) for Alternative flow 1.
        """
        name = (itemData.get("name") or "").strip()
        description = (itemData.get("description") or "").strip()
        category = (itemData.get("category") or "").strip()
        try:
            price = round(float(itemData.get("price", "")), 2)
        except (TypeError, ValueError):
            price = 0
        if name == "" or category == "" or price <= 0 or len(name) > 100:
            return None, "Please fill in all required fields with valid values"
        return {"name": name, "description": description[:500], "price": price,
                "category": category[:50],
                "isAvailable": bool(itemData.get("isAvailable"))}, None

    def addItem(self, itemData):
        """Validate and insert a new item (steps 8-11)."""
        cleanData, error = self.validateItemData(itemData)
        if error:
            return {"success": False, "message": error}
        itemId = MenuItem.insertItem(cleanData)
        return {"success": True, "message": "Menu item added successfully", "itemId": itemId}

    def updateItem(self, itemId, itemData):
        """Validate and update an existing item (steps 13-16)."""
        cleanData, error = self.validateItemData(itemData)
        if error:
            return {"success": False, "message": error}
        if not MenuItem.updateItemRecord(itemId, cleanData):
            return {"success": False, "message": "The menu item was not found"}
        return {"success": True, "message": "Menu item updated successfully"}

    def deleteItem(self, itemId):
        """Delete an item (steps 18-20)."""
        if not MenuItem.deleteItemRecord(itemId):
            return {"success": False, "message": "The menu item was not found"}
        return {"success": True, "message": "Menu item deleted successfully"}
