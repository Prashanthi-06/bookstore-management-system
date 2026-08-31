# Chapter & Verse — Bookstore Management System

Django + MySQL bookstore application built for the **Virtual Python Full Stack Internship** (Task ID: `PY-EC-003`, Data Alcott Systems).

> Task link: https://www.freeinternships.in/blog/

## Features

| Feature | Status |
|---|---|
| Book catalog (genres, authors, search, filter, sort, pagination) | ✅ |
| Inventory management (stock, low-stock badges, out-of-stock handling) | ✅ |
| Shopping cart (add / update / remove, live totals) | ✅ |
| Checkout (shipping address, payment method, order summary) | ✅ |
| User authentication (register, login, logout, profile) | ✅ |
| Order management (history, status, detail) | ✅ |
| Reviews & ratings (auto-averaged per book) | ✅ |
| Wishlist | ✅ |
| Responsive design (Bootstrap 5) | ✅ |
| Admin panel with custom list views/filters | ✅ |

## Tech Stack

- **Backend:** Django 4.x, Python 3.8+
- **Database:** MySQL 8.x (via `mysqlclient`), Django ORM
- **Frontend:** HTML5, Bootstrap 5, vanilla JS
- **Auth:** Django's built-in authentication system

## Project Structure

```
bookstore_project/
├── manage.py
├── requirements.txt
├── database.sql              # Reference schema (see "Database dump" below)
├── .env.example               # Copy to .env and fill in real values
├── bookstore/                 # Project settings, root urls
├── books/                     # Catalog, cart, checkout, orders, reviews, wishlist
│   ├── models.py
│   ├── views.py
│   ├── admin.py
│   ├── forms.py
│   ├── signals.py             # keeps Book.average_rating in sync with reviews
│   ├── management/commands/seed_books.py   # sample data loader
│   ├── templates/books/
│   └── static/{css,js}/
├── accounts/                  # Registration, login/logout, profile, password reset
│   ├── models.py              # Profile (extends User)
│   ├── forms.py
│   └── views.py
└── templates/                 # base.html, registration/, accounts/
```

## Setup Instructions

### 1. Clone & create a virtual environment

```bash
git clone https://github.com/your-username/bookstore-management.git
cd bookstore-management
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> `mysqlclient` needs MySQL's development headers to build. On Ubuntu/Debian:
> `sudo apt-get install default-libmysqlclient-dev build-essential pkg-config`
> On macOS: `brew install mysql-client pkg-config` (and export the pkg-config path it prints).

### 3. Configure the database

Create the MySQL database and user:

```sql
CREATE DATABASE bookstore_db CHARACTER SET utf8mb4;
CREATE USER 'bookstore_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON bookstore_db.* TO 'bookstore_user'@'localhost';
FLUSH PRIVILEGES;
```

Copy `.env.example` to `.env` and fill in your real values:

```bash
cp .env.example .env
```

**Quick local testing without MySQL:** set `DJANGO_USE_SQLITE=True` in `.env` to run on SQLite instead — useful for verifying the app works before wiring up MySQL.

### 4. Run migrations & create an admin user

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 5. Load sample data (20+ books)

```bash
python manage.py seed_books
```

This creates 10 genres, 12 authors, and 24 sample books (some featured, some bestsellers, some out of stock, some discounted) so the catalog isn't empty on first run. Add real cover images via `/admin/`.

### 6. Run the development server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`. Admin panel: `http://127.0.0.1:8000/admin/`.

### 7. Run tests

```bash
python manage.py test
```

### 8. Collect static files & deploy

```bash
python manage.py collectstatic
```

Then deploy on PythonAnywhere / AWS / Heroku per their Django deployment docs — set `DJANGO_DEBUG=False`, a real `DJANGO_SECRET_KEY`, and your production `DJANGO_ALLOWED_HOSTS` as environment variables there.

## Database dump

`database.sql` in this repo documents the schema by hand for quick reference. The **authoritative** schema is whatever `python manage.py migrate` generates from `books/models.py` and `accounts/models.py` — after migrating, produce the real dump with:

```bash
mysqldump -u bookstore_user -p bookstore_db > database.sql
```

## How the pieces fit together

- **Cart** is a real DB table tied to the logged-in user (not a session cart), so it survives logouts and works from any device.
- **Checkout** validates stock at submit time, creates an `Order` + snapshot `OrderItem` rows (so historical orders don't change if a book's price/title changes later), decrements stock, and empties the cart — all inside one atomic transaction.
- **Reviews** are one-per-user-per-book (`unique_together`); a signal recalculates `Book.average_rating` / `total_reviews` whenever a review is added or removed.
- **Wishlist** is a simple toggle from the book detail page or catalog cards.

## Notes

- Payment integration is modeled as a **payment method selection** (COD / Card / UPI / Net Banking) with a `payment_status` field on `Order`, rather than wiring up a real payment gateway — swap in Razorpay/Stripe by handling `payment_method == 'card'` in the `checkout` view.
- Email backend defaults to the console (prints password-reset emails to the terminal) — point `EMAIL_BACKEND` at a real SMTP service for production.

---
Built as part of the Virtual Python Full Stack Internship — Data Alcott Systems.
