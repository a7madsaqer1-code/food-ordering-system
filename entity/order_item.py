"""
order_item.py
-------------
Entity class OrderItem: one line of an order (a menu item and its quantity).
Table: order_items
"""


class OrderItem:
    """Represents one line of an order."""

    def __init__(self, orderItemId, orderId, itemId, itemName, quantity, unitPrice):
        self.orderItemId = orderItemId
        self.orderId = orderId
        self.itemId = itemId
        self.itemName = itemName      # copy of the name at ordering time
        self.quantity = quantity
        self.unitPrice = unitPrice    # copy of the price at ordering time

    def getLineTotal(self):
        """Return quantity x unit price for this line."""
        return round(self.quantity * self.unitPrice, 2)

    @staticmethod
    def saveOrderItems(orderId, validatedItems, connection):
        """Insert all lines of an order; return the number saved (Place Order, step 9).

        Runs on the same connection as Order.saveOrder(), so both are
        committed or rolled back together.
        """
        connection.executemany(
            "INSERT INTO order_items (order_id, item_id, item_name, quantity, unit_price) "
            "VALUES (?, ?, ?, ?, ?)",
            [(orderId, item["itemId"], item["itemName"], item["quantity"], item["unitPrice"])
             for item in validatedItems])
        return len(validatedItems)
