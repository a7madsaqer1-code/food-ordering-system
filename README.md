# Food Ordering System

Course project for **Web and Multimedia Engineering (WDMM 3314)**, Islamic University of Gaza.
Student: Ahmad Adnan Saqer (120222069). Instructor: Dr. Abdelkareem Alashqar.

A web-based food ordering system written **from scratch without any software framework**:
Python 3 (built-in `http.server` and `sqlite3`), HTML, CSS, and plain JavaScript.

## Features (use cases)

| # | Use case | Actor |
|---|----------|-------|
| 1 | User Login | Customer, Restaurant Manager |
| 2 | Browse Menu (no login) | Customer |
| 3 | Place Order | Customer |
| 4 | Track Order Status (auto refresh) | Customer |
| 5 | Manage Menu Items (add / update / delete) | Restaurant Manager |
| 6 | Update Order Status (Pending → Preparing → Out for Delivery → Delivered) | Restaurant Manager |

## How to run

1. Install Python 3.8 or newer (nothing else is needed).
2. Open a terminal in this folder and run:

   ```
   python app.py
   ```

3. Open <http://127.0.0.1:8000> in a web browser.

The database file `food_ordering.db` is created automatically on the first run, with demo data.

### Demo accounts

| Role | Email | Password |
|------|-------|----------|
| Customer | customer@example.com | Customer@123 |
| Customer | sara@example.com | Customer@123 |
| Restaurant Manager | manager@example.com | Manager@123 |

## Run the tests

```
python -m unittest discover -v tests
```

22 automated tests (unit tests of the control classes and system tests through HTTP).

## Project structure (Boundary-Control-Entity)

```
app.py                  entry point: web server and request routing
boundary/               page classes (LoginPage, MenuPage, OrderPage, OrderTrackingPage,
                        MenuManagementPage, OrderManagementPage) + view.py helpers
control/                AuthController, MenuController, OrderController
entity/                 User, MenuItem, Order, OrderItem + database.py (SQLite)
templates/              HTML templates
static/                 style.css and app.js
tests/                  automated tests
```

## Security

- Passwords are stored as salted PBKDF2-SHA256 hashes.
- All SQL statements use parameterized queries.
- All user data is HTML-escaped before it is shown.
- Role-based access: manager pages are blocked for customers and visitors.
- Session cookie is `HttpOnly` and `SameSite=Strict`.
