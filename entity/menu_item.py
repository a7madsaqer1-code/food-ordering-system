"""
menu_item.py
------------
Entity class MenuItem: one food item on the restaurant menu.
Table: menu_items
"""

from entity.database import getConnection


class MenuItem:
    """Represents one food item with its price, category, and availability."""

    def __init__(self, itemId, name, description, price, category, isAvailable):
        self.itemId = itemId
        self.name = name
        self.description = description
        self.price = price
        self.category = category
        self.isAvailable = bool(isAvailable)

    @staticmethod
    def fromRow(row):
        """Build a MenuItem object from a database row."""
        return MenuItem(row["item_id"], row["name"], row["description"],
                        row["price"], row["category"], row["is_available"])

    @staticmethod
    def findAvailableItems():
        """Return the items that customers can order, oldest first (Browse Menu, step 3)."""
        connection = getConnection()
        try:
            rows = connection.execute(
                "SELECT * FROM menu_items WHERE is_available = 1 "
                "ORDER BY item_id").fetchall()     # categories keep the order they were added in
        finally:
            connection.close()
        return [MenuItem.fromRow(row) for row in rows]

    @staticmethod
    def findAllItems():
        """Return all items, available or not (Manage Menu Items, step 3)."""
        connection = getConnection()
        try:
            rows = connection.execute(
                "SELECT * FROM menu_items ORDER BY category, name").fetchall()
        finally:
            connection.close()
        return [MenuItem.fromRow(row) for row in rows]

    @staticmethod
    def verifyAvailabilityAndPrices(itemsList, connection):
        """Check every requested item and read its current price (Place Order, step 4).

        itemsList is a list of {"itemId": int, "quantity": int}.
        Returns a list of validated items with name and unit price,
        or None if any item does not exist or is not available.
        The connection is passed in so this runs inside the order transaction.
        """
        validatedItems = []
        for entry in itemsList:
            row = connection.execute(
                "SELECT * FROM menu_items WHERE item_id = ? AND is_available = 1",
                (entry["itemId"],)).fetchone()
            if row is None:
                return None
            validatedItems.append({
                "itemId": row["item_id"],
                "itemName": row["name"],
                "quantity": entry["quantity"],
                "unitPrice": row["price"],
            })
        return validatedItems

    @staticmethod
    def insertItem(itemData):
        """Insert a new menu item and return its id (Manage Menu Items, step 10)."""
        connection = getConnection()
        try:
            cursor = connection.execute(
                "INSERT INTO menu_items (name, description, price, category, is_available) "
                "VALUES (?, ?, ?, ?, ?)",
                (itemData["name"], itemData["description"], itemData["price"],
                 itemData["category"], 1 if itemData["isAvailable"] else 0))
            connection.commit()
            return cursor.lastrowid
        finally:
            connection.close()

    @staticmethod
    def updateItemRecord(itemId, itemData):
        """Update an existing item; return True if a row was changed (step 15)."""
        connection = getConnection()
        try:
            cursor = connection.execute(
                "UPDATE menu_items SET name = ?, description = ?, price = ?, "
                "category = ?, is_available = ? WHERE item_id = ?",
                (itemData["name"], itemData["description"], itemData["price"],
                 itemData["category"], 1 if itemData["isAvailable"] else 0, itemId))
            connection.commit()
            return cursor.rowcount == 1
        finally:
            connection.close()

    @staticmethod
    def deleteItemRecord(itemId):
        """Delete an item; return True if a row was deleted (step 19).

        Old orders keep the item name and price, because order_items stores
        a copy of them (item_id becomes NULL through ON DELETE SET NULL).
        """
        connection = getConnection()
        try:
            cursor = connection.execute(
                "DELETE FROM menu_items WHERE item_id = ?", (itemId,))
            connection.commit()
            return cursor.rowcount == 1
        finally:
            connection.close()
