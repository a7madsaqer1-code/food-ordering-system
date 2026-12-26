"""
order_tracking_page.py
----------------------
Boundary class OrderTrackingPage (Track Order Status, Section 2.3.4).
"""

from boundary.view import (e, htmlResponse, jsonResponse, messageBox, money, renderPage,
                           statusProgress)


class OrderTrackingPage:
    """Shows the customer's orders and their current status."""

    def __init__(self, orderController):
        self.orderController = orderController

    def openOrderTrackingPage(self, user):
        """The customer opens the Order Tracking page (sequence step 1)."""
        result = self.orderController.getOrderStatus(user["userId"])     # step 2
        if not result["success"]:                                         # alternative flows
            content = "<h1>My Orders</h1>" + messageBox(result["message"], isError=True)
            return htmlResponse(renderPage("My Orders", content, user))
        return self.displayOrderStatus(result["orders"], user)

    def displayOrderStatus(self, orderStatusList, user):
        """Show each order with its number, total, status, and a progress bar (step 6)."""
        flow = self.orderController.STATUS_FLOW
        cards = "".join(
            '<div class="order-card"><div class="order-head"><strong>Order #%d</strong>'
            '<span class="muted">%s</span><span class="price">%s</span>'
            '<span class="status" id="status-%d">%s</span></div>%s</div>'
            % (o["orderId"], e(o["createdAt"]), money(o["totalAmount"]), o["orderId"],
               e(o["status"]), statusProgress(o["status"], o["orderId"], flow))
            for o in orderStatusList)
        content = ('<h1>My Orders</h1><p class="hint">The status refreshes automatically '
                   'every 10 seconds.</p>' + cards)
        return htmlResponse(renderPage("My Orders", content, user,
                                       '<script src="/static/app.js"></script>'))

    def refreshOrderStatus(self, user):
        """Return the current statuses as JSON for the automatic refresh (normal flow step 5)."""
        result = self.orderController.getOrderStatus(user["userId"])
        return jsonResponse(result.get("orders", []))
