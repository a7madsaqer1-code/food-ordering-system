"""
order.py
--------
Entity class Order: a food order placed by a customer.
Table: orders
"""

from entity.database import getConnection


class Order:
    """Represents one customer order and its current status."""

    def __init__(self, orderId, customerId, totalAmount, deliveryAddress, status,
                 createdAt, customerName=""):
        self.orderId = orderId
        self.customerId = customerId
        self.totalAmount = totalAmount
        self.deliveryAddress = deliveryAddress
        self.status = status
        self.createdAt = createdAt
        self.customerName = customerName   # filled only by findActiveOrders()

    @staticmethod
    def fromRow(row):
        """Build an Order object from a database row."""
        name = row["full_name"] if "full_name" in row.keys() else ""
        return Order(row["order_id"], row["customer_id"], row["total_amount"],
                     row["delivery_address"], row["status"], row["created_at"], name)

    @staticmethod
    def saveOrder(customerId, totalAmount, deliveryAddress, status, connection):
        """Insert the order and return its new id (Place Order, step 7).

        The connection is passed in by OrderController so the order and its
        items are saved in one transaction.
        """
        cursor = connection.execute(
            "INSERT INTO orders (customer_id, total_amount, delivery_address, status) "
            "VALUES (?, ?, ?, ?)",
            (customerId, totalAmount, deliveryAddress, status))
        return cursor.lastrowid

    @staticmethod
    def findOrdersByCustomer(customerId):
        """Return all orders of one customer, newest first (Track Order Status, step 3)."""
        connection = getConnection()
        try:
            rows = connection.execute(
                "SELECT * FROM orders WHERE customer_id = ? ORDER BY order_id DESC",
                (customerId,)).fetchall()
        finally:
            connection.close()
        return [Order.fromRow(row) for row in rows]

    @staticmethod
    def findActiveOrders():
        """Return the orders that are not delivered yet (Update Order Status, step 3)."""
        connection = getConnection()
        try:
            rows = connection.execute(
                "SELECT o.*, u.full_name FROM orders o "
                "JOIN users u ON u.user_id = o.customer_id "
                "WHERE o.status <> 'Delivered' ORDER BY o.order_id").fetchall()
        finally:
            connection.close()
        return [Order.fromRow(row) for row in rows]

    @staticmethod
    def findOrderById(orderId):
        """Return one order, or None if it does not exist."""
        connection = getConnection()
        try:
            row = connection.execute(
                "SELECT * FROM orders WHERE order_id = ?", (orderId,)).fetchone()
        finally:
            connection.close()
        return Order.fromRow(row) if row else None

    @staticmethod
    def updateStatus(orderId, newStatus):
        """Save the new status of an order; return True on success (step 10)."""
        connection = getConnection()
        try:
            cursor = connection.execute(
                "UPDATE orders SET status = ? WHERE order_id = ?", (newStatus, orderId))
            connection.commit()
            return cursor.rowcount == 1
        finally:
            connection.close()
