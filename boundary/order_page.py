"""
order_page.py
-------------
Boundary class OrderPage (Place Order, Section 2.3.3).
"""

from boundary.view import e, htmlResponse, messageBox, money, renderPage


class OrderPage:
    """Lets the customer choose items and quantities, enter an address, and submit the order."""

    def __init__(self, orderController, menuController):
        self.orderController = orderController
        self.menuController = menuController

    def openOrderPage(self, user, errorMessage="", deliveryAddress=""):
        """Show the available items with a quantity box for each one."""
        result = self.menuController.loadMenu()
        parts = ["<h1>Place Order</h1>", messageBox(errorMessage, isError=True)]
        if not result["success"]:
            parts.append(messageBox(result["message"], isError=True))
            return htmlResponse(renderPage("Place Order", "".join(parts), user))

        parts.append('<form method="post" action="/order" id="orderForm">'
                     '<table><tr><th>Item</th><th>Price</th><th>Quantity</th></tr>')
        for category, items in result["menu"].items():
            parts.append('<tr class="category"><td colspan="3">%s</td></tr>' % e(category))
            for item in items:
                parts.append(
                    '<tr><td>%s</td><td>%s</td><td><input type="number" name="qty_%d" '
                    'min="0" max="50" value="0" data-price="%.2f" class="qty"></td></tr>'
                    % (e(item.name), money(item.price), item.itemId, item.price))
        parts.append('</table><p class="total">Total: <span id="total">%s</span></p>'
                     '<label>Delivery address<textarea name="deliveryAddress" required '
                     'maxlength="300">%s</textarea></label>'
                     '<button type="submit">Submit Order</button></form>'
                     % (money(0), e(deliveryAddress)))
        return htmlResponse(renderPage("Place Order", "".join(parts), user,
                                       '<script src="/static/app.js"></script>'))

    def selectItemsAndQuantities(self, formData):
        """Read the chosen items and quantities from the form (sequence step 1).

        Returns itemsList: [{"itemId": int, "quantity": int}, ...] without zero quantities.
        """
        itemsList = []
        for field, value in formData.items():
            if field.startswith("qty_"):
                try:
                    itemId, quantity = int(field[4:]), int(value)
                except ValueError:
                    continue
                if quantity > 0:
                    itemsList.append({"itemId": itemId, "quantity": quantity})
        return itemsList

    def submitOrder(self, user, itemsList, deliveryAddress):
        """Send the order to OrderController (steps 2-3)."""
        result = self.orderController.createOrder(user["userId"], itemsList, deliveryAddress)
        if not result["success"]:                            # alternative flows 1 and 2
            return self.openOrderPage(user, result["message"], deliveryAddress or "")
        return self.displayOrderReceipt(result["orderId"], result["totalAmount"], user)

    def displayOrderReceipt(self, orderId, totalAmount, user):
        """Show the receipt with the order number and total amount (step 12)."""
        content = ('<h1>Order Received</h1>'
                   + messageBox("Your order has been placed successfully.")
                   + '<div class="receipt"><p>Order number: <b>#%d</b></p>'
                     '<p>Total amount: <b>%s</b></p><p>Status: <b>Pending</b></p></div>'
                     '<p><a class="button" href="/tracking">Track my orders</a></p>'
                   % (orderId, money(totalAmount)))
        return htmlResponse(renderPage("Order Receipt", content, user))
