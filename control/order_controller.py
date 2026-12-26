"""
order_controller.py
-------------------
Control class OrderController: business logic of orders
(Place Order 2.3.3, Track Order Status 2.3.4, Update Order Status 2.3.6).
"""

import sqlite3

from entity.database import getConnection
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem


class OrderController:
    """Creates orders, reports their status, and moves them through the lifecycle."""

    # The only allowed order of statuses (Section 2.1 and 2.3.6).
    STATUS_FLOW = ["Pending", "Preparing", "Out for Delivery", "Delivered"]
    MAX_QUANTITY = 50

    # ---------- Place Order ----------
    def createOrder(self, customerId, itemsList, deliveryAddress):
        """Validate and save a new order with its items (sequence step 3).

        itemsList is a list of {"itemId": int, "quantity": int}.
        Returns orderConfirmation {"success": True, "orderId", "totalAmount"}
        (step 11) or {"success": False, "message"} for the alternative flows.
        """
        deliveryAddress = (deliveryAddress or "").strip()
        itemsList = [entry for entry in itemsList
                     if 0 < entry.get("quantity", 0) <= self.MAX_QUANTITY]
        if not itemsList or deliveryAddress == "":                    # Alt. flow 1
            return {"success": False,
                    "message": "Please select at least one item and enter a delivery address"}

        connection = getConnection()
        try:
            with connection:   # one transaction: commit on success, rollback on error
                validatedItems = MenuItem.verifyAvailabilityAndPrices(itemsList, connection)
                if validatedItems is None:                            # Alt. flow 2
                    return {"success": False,
                            "message": "One or more selected items are no longer available"}
                totalAmount = self.calculateTotalAmount(validatedItems)        # step 6
                orderId = Order.saveOrder(customerId, totalAmount, deliveryAddress[:300],
                                          "Pending", connection)              # steps 7-8
                OrderItem.saveOrderItems(orderId, validatedItems, connection)  # steps 9-10
        except sqlite3.Error:
            return {"success": False,
                    "message": "The order could not be saved. Please try again later"}
        finally:
            connection.close()
        return {"success": True, "orderId": orderId, "totalAmount": totalAmount}

    def calculateTotalAmount(self, validatedItems):
        """Return the sum of quantity x unit price of all items (step 6)."""
        return round(sum(item["quantity"] * item["unitPrice"] for item in validatedItems), 2)

    # ---------- Track Order Status ----------
    def getOrderStatus(self, customerId):
        """Return the orders of one customer with their status (sequence step 2).

        Returns {"success": True, "orders": [...]} or {"success": False, "message"}.
        """
        try:
            orderRecords = Order.findOrdersByCustomer(customerId)    # steps 3-4
        except sqlite3.Error:                                        # Alt. flow 2
            return {"success": False,
                    "message": "Order status is temporarily unavailable. Please try again later"}
        if not orderRecords:                                         # Alt. flow 1
            return {"success": False, "message": "You have not placed any orders yet"}
        orderStatusList = [{"orderId": o.orderId, "totalAmount": o.totalAmount,
                            "status": o.status, "createdAt": o.createdAt}
                           for o in orderRecords]
        return {"success": True, "orders": orderStatusList}          # step 5

    # ---------- Update Order Status ----------
    def getIncomingOrders(self):
        """Return the orders that are not delivered yet (sequence step 2)."""
        try:
            orderRecords = Order.findActiveOrders()
        except sqlite3.Error:
            return {"success": False,
                    "message": "Orders are temporarily unavailable. Please try again later"}
        if not orderRecords:                                         # Alt. flow 1
            return {"success": False, "message": "There are no incoming orders"}
        return {"success": True, "orders": orderRecords}

    def validateStatusTransition(self, orderId, newStatus):
        """Return True only if newStatus is the next status of the order (step 9)."""
        order = Order.findOrderById(orderId)
        if order is None or newStatus not in self.STATUS_FLOW:
            return False
        currentIndex = self.STATUS_FLOW.index(order.status)
        return self.STATUS_FLOW.index(newStatus) == currentIndex + 1

    def updateOrderStatus(self, orderId, newStatus):
        """Move an order to its next status (sequence step 8)."""
        if not self.validateStatusTransition(orderId, newStatus):    # Alt. flow 2
            return {"success": False, "message": "Invalid status change"}
        Order.updateStatus(orderId, newStatus)                       # steps 10-11
        return {"success": True,
                "message": "Order #%d is now %s" % (orderId, newStatus)}
