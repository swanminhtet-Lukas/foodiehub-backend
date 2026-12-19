# FoodieHub – Food Ordering Backend

FoodieHub is a Django REST Framework API for a simple food ordering platform. It is a separate project concept from an event-management backend.

## Features
- Customer registration and token authentication
- Restaurant management
- Food categories and menu items
- Menu filtering by restaurant, category, and availability
- Place orders containing multiple menu items
- Automatic order total calculation using the menu price at order time
- Customers can view their own orders and cancel pending orders
- Staff can manage restaurants, menus, and order statuses through the API or Django admin

## Requirements
- Python 3.10 or newer
- pip

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows PowerShell
# .\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create database tables
python manage.py makemigrations orders
python manage.py migrate

# 4. Create an administrator account
python manage.py createsuperuser

# 5. Start the development server
python manage.py runserver
```

Open the API at `http://127.0.0.1:8000/api/` and the admin site at `http://127.0.0.1:8000/admin/`.

## API endpoints

| Method | Endpoint | Purpose | Login required |
|---|---|---|---|
| POST | `/api/register/` | Create a customer account | No |
| POST | `/api/auth/token/` | Get an authentication token | No |
| GET | `/api/restaurants/` | List restaurants | No |
| POST | `/api/restaurants/` | Add a restaurant | Staff |
| GET | `/api/categories/` | List food categories | No |
| POST | `/api/categories/` | Add a category | Staff |
| GET | `/api/menu-items/` | List menu items | No |
| GET | `/api/menu-items/?restaurant=1` | Filter menu by restaurant | No |
| GET | `/api/menu-items/?category=1` | Filter menu by category | No |
| POST | `/api/menu-items/` | Add a menu item | Staff |
| GET | `/api/orders/` | List the signed-in customer's orders | Yes |
| POST | `/api/orders/` | Place an order | Yes |
| GET | `/api/orders/my-orders/` | List own orders | Yes |
| PATCH | `/api/orders/{id}/` | Cancel a pending order (customer) or update it (staff) | Yes |

## Example requests

### Register a customer

```http
POST /api/register/
Content-Type: application/json

{
  "username": "alex",
  "email": "alex@example.com",
  "password": "StrongPass123!"
}
```

### Get a token

```http
POST /api/auth/token/
Content-Type: application/json

{
  "username": "alex",
  "password": "StrongPass123!"
}
```

Use the returned token in later requests:

```http
Authorization: Token YOUR_TOKEN_HERE
```

### Place an order

```http
POST /api/orders/
Authorization: Token YOUR_TOKEN_HERE
Content-Type: application/json

{
  "restaurant": 1,
  "delivery_address": "12 Example Road, Bangkok",
  "order_items": [
    {"menu_item": 1, "quantity": 2},
    {"menu_item": 3, "quantity": 1}
  ]
}
```

The backend checks that the restaurant is open, each item belongs to that restaurant, and each item is available. It then calculates the total on the server.

### Cancel a pending order

```http
PATCH /api/orders/1/
Authorization: Token YOUR_TOKEN_HERE
Content-Type: application/json

{
  "status": "cancelled"
}
```

## Database models
- `Restaurant`: restaurant details and open/closed status
- `Category`: food category, such as drinks or main dishes
- `MenuItem`: food name, price, restaurant, category, and availability
- `Order`: customer, restaurant, delivery address, status, and total
- `OrderItem`: menu item, quantity, and the saved unit price for an order

## Important notes
This is a learning/development project. Before production use, set a secure environment-based `SECRET_KEY`, set `DEBUG=False`, restrict `ALLOWED_HOSTS` and CORS origins, use HTTPS, and add payment-provider integration rather than storing payment card details. The project uses SQLite for easy local setup.
# foodiehub-backend
