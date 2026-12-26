// Food Ordering System - browser-side script (plain JavaScript, no library).

document.addEventListener("DOMContentLoaded", function () {

    // ---- Place Order page: show the order total while the customer types ----
    var orderForm = document.getElementById("orderForm");
    if (orderForm) {
        var updateTotal = function () {
            var total = 0;
            orderForm.querySelectorAll("input.qty").forEach(function (box) {
                var quantity = parseInt(box.value, 10) || 0;
                total += quantity * parseFloat(box.dataset.price);
            });
            document.getElementById("total").textContent = "\u20aa" + total.toFixed(2);
            return total;
        };
        orderForm.addEventListener("input", updateTotal);
        // Client-side check; the server checks the same rule again.
        orderForm.addEventListener("submit", function (event) {
            if (updateTotal() === 0) {
                event.preventDefault();
                alert("Please select at least one item and enter a delivery address");
            }
        });
    }

    // ---- Manage Menu page: ask before deleting an item ----
    document.querySelectorAll("form.confirm-delete").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!confirm("Are you sure you want to delete this menu item?")) {
                event.preventDefault();          // Alternative flow 2 of 2.3.5
            }
        });
    });

    // ---- Order Tracking page: refresh the statuses every 10 seconds ----
    if (document.querySelector("span[id^='status-']")) {
        setInterval(function () {
            fetch("/api/order-status", { credentials: "same-origin" })
                .then(function (response) { return response.json(); })
                .then(function (orders) {
                    orders.forEach(function (order) {
                        var badge = document.getElementById("status-" + order.orderId);
                        if (badge) { badge.textContent = order.status; }
                    });
                })
                .catch(function () { /* keep the last known status */ });
        }, 10000);
    }
});
