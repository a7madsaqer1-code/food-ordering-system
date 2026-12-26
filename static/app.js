// Food Ordering System - browser-side script (plain JavaScript, no library).

document.addEventListener("DOMContentLoaded", function () {

    // ---- Place Order page: + / - buttons, order summary and total ----
    var orderForm = document.getElementById("orderForm");
    if (orderForm) {
        var boxes = orderForm.querySelectorAll("input.qty");

        var updateSummary = function () {
            var total = 0, list = document.getElementById("summaryList");
            list.textContent = "";
            boxes.forEach(function (box) {
                var quantity = Math.max(0, Math.min(50, parseInt(box.value, 10) || 0));
                if (quantity > 0) {
                    var lineTotal = quantity * parseFloat(box.dataset.price);
                    total += lineTotal;
                    // textContent (not innerHTML), so an item name can never run as code
                    var li = document.createElement("li");
                    var name = document.createElement("span");
                    var price = document.createElement("span");
                    name.textContent = quantity + " \u00d7 " + box.dataset.name;
                    price.textContent = "\u20aa" + lineTotal.toFixed(2);
                    li.appendChild(name);
                    li.appendChild(price);
                    list.appendChild(li);
                }
            });
            if (!list.children.length) {
                var empty = document.createElement("li");
                empty.className = "empty";
                empty.textContent = "No items yet";
                list.appendChild(empty);
            }
            document.getElementById("total").textContent = "\u20aa" + total.toFixed(2);
            return total;
        };

        orderForm.querySelectorAll("button.step").forEach(function (button) {
            button.addEventListener("click", function () {
                var box = button.parentNode.querySelector("input.qty");
                var value = (parseInt(box.value, 10) || 0) + parseInt(button.dataset.step, 10);
                box.value = Math.max(0, Math.min(50, value));
                updateSummary();
            });
        });
        orderForm.addEventListener("input", updateSummary);

        // Client-side check; the server checks the same rule again.
        orderForm.addEventListener("submit", function (event) {
            if (updateSummary() === 0) {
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
        var steps = ["Pending", "Preparing", "Out for Delivery", "Delivered"];
        setInterval(function () {
            fetch("/api/order-status", { credentials: "same-origin" })
                .then(function (response) { return response.json(); })
                .then(function (orders) {
                    orders.forEach(function (order) {
                        var badge = document.getElementById("status-" + order.orderId);
                        if (badge) { badge.textContent = order.status; }
                        var bar = document.getElementById("progress-" + order.orderId);
                        if (bar) {
                            var current = steps.indexOf(order.status);
                            bar.querySelectorAll("li").forEach(function (li, i) {
                                li.classList.toggle("done", i <= current);
                            });
                        }
                    });
                })
                .catch(function () { /* keep the last known status */ });
        }, 10000);
    }
});
