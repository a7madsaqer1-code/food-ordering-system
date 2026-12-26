"""
order_page.py
-------------
Boundary class OrderPage (Place Order, Section 2.3.3).
"""

from boundary.view import categoryIcon, e, htmlResponse, messageBox, money, renderPage


class OrderPage:
    """Lets the customer choose items and quantities, enter an address, and submit the order."""

    def __init__(self, orderController, menuController):
        self.orderController = orderController
        self.menuController = menuController

    def openOrderPage(self, user, errorMessage="", deliveryAddress=""):
        """Show the available items with + and - buttons, and the order summary."""
        result = self.menuController.loadMenu()
        parts = ["<h1>Place Order</h1>", messageBox(errorMessage, isError=True)]
        if not result["success"]:
            parts.append(messageBox(result["message"], isError=True))
            return htmlResponse(renderPage("Place Order", "".join(parts), user))

        parts.append('<form method="post" action="/order" id="orderForm" class="order-layout">'
                     '<div class="order-items">')
        for category, items in result["menu"].items():
            parts.append('<h2 class="category-title">%s%s</h2>' % (categoryIcon(category), e(category)))
            for item in items:
                # The number box keeps the field name qty_<itemId> that selectItemsAndQuantities() reads.
                parts.append(
                    '<div class="order-row"><div class="order-info"><strong>%s</strong>'
                    '<span>%s</span></div><span class="price">%s</span>'
                    '<div class="stepper"><button type="button" class="step" data-step="-1" '
                    'aria-label="Remove one">&minus;</button>'
                    '<input type="number" name="qty_%d" min="0" max="50" value="0" '
                    'data-price="%.2f" data-name="%s" class="qty" aria-label="Quantity">'
                    '<button type="button" class="step" data-step="1" aria-label="Add one">+</button>'
                    '</div></div>'
                    % (e(item.name), e(item.description), money(item.price),
                       item.itemId, item.price, e(item.name)))
        parts.append('</div><aside class="summary"><h2>Your order</h2>'
                     '<ul id="summaryList"><li class="empty">No items yet</li></ul>'
                     '<p class="total">Total: <span id="total">%s</span></p>'
                     '<label>Delivery address<textarea name="deliveryAddress" required '
                     'maxlength="300" placeholder="City, street, building">%s</textarea></label>'
                     '<button type="submit" class="wide">Submit Order</button></aside></form>'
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
        content = ('<div class="receipt"><div class="check">&#10003;</div><h1>Order Received</h1>'
                   + messageBox("Your order has been placed successfully.")
                   + '<dl><dt>Order number</dt><dd>#%d</dd><dt>Total amount</dt><dd>%s</dd>'
                     '<dt>Status</dt><dd><span class="status">Pending</span></dd></dl>'
                     '<a class="button wide" href="/tracking">Track my order</a></div>'
                   % (orderId, money(totalAmount)))
        return htmlResponse(renderPage("Order Receipt", content, user))
