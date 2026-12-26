"""
order_management_page.py
------------------------
Boundary class OrderManagementPage (Update Order Status, Section 2.3.6).
Only a Restaurant Manager can open it (checked in app.py).
"""

from boundary.view import e, htmlResponse, messageBox, money, renderPage


class OrderManagementPage:
    """Lets the restaurant manager view incoming orders and update their status."""

    def __init__(self, orderController):
        self.orderController = orderController

    def openOrderManagementPage(self, user, message="", isError=False):
        """The manager opens the Order Management page (sequence step 1)."""
        result = self.orderController.getIncomingOrders()              # step 2
        if not result["success"]:                                      # alternative flow 1
            content = ("<h1>Manage Orders</h1>" + messageBox(message, isError)
                       + messageBox(result["message"]))
            return htmlResponse(renderPage("Manage Orders", content, user))
        return self.displayOrders(result["orders"], user, message, isError)

    def displayOrders(self, ordersList, user, message="", isError=False):
        """Show counters per status and each order with a button to its next status (step 6)."""
        flow = self.orderController.STATUS_FLOW
        counts = {status: 0 for status in flow[:-1]}
        for order in ordersList:
            counts[order.status] += 1
        stats = '<div class="stats"><div class="stat"><b>%d</b><span>Active orders</span></div>%s</div>' % (
            len(ordersList), "".join('<div class="stat"><b>%d</b><span>%s</span></div>' % (n, e(s))
                                     for s, n in counts.items()))
        rows = []
        for order in ordersList:
            nextStatus = flow[flow.index(order.status) + 1]
            rows.append(
                '<tr><td data-label="Order">#%d</td><td data-label="Customer">%s</td>'
                '<td data-label="Total">%s</td><td data-label="Address">%s</td>'
                '<td data-label="Status"><span class="status">%s</span></td><td>'
                '<form method="post" action="/manager/orders/status">'
                '<input type="hidden" name="orderId" value="%d">'
                '<input type="hidden" name="newStatus" value="%s">'
                '<button type="submit">Move to %s</button></form></td></tr>'
                % (order.orderId, e(order.customerName), money(order.totalAmount),
                   e(order.deliveryAddress), e(order.status), order.orderId,
                   e(nextStatus), e(nextStatus)))
        content = ("<h1>Manage Orders</h1>" + messageBox(message, isError) + stats
                   + '<table class="responsive"><thead><tr><th>Order</th><th>Customer</th><th>Total</th>'
                     '<th>Delivery address</th><th>Status</th><th>Action</th></tr></thead><tbody>'
                   + "".join(rows) + "</tbody></table>")
        return htmlResponse(renderPage("Manage Orders", content, user))

    def selectNewStatus(self, user, orderId, newStatus):
        """The manager chooses the new status of an order (step 7)."""
        updateResult = self.orderController.updateOrderStatus(orderId, newStatus)   # step 8
        return self.displayUpdatedStatus(orderId, newStatus, updateResult, user)

    def displayUpdatedStatus(self, orderId, newStatus, updateResult, user):
        """Show the updated order list with the result message (step 13)."""
        return self.openOrderManagementPage(user, updateResult["message"],
                                            not updateResult["success"])
