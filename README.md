# 🛒 Smart Retail System

A full-stack retail management system built with Python (Flask) and SQLite. Features a clean web dashboard for managing inventory, recording sales, and viewing analytics.

## Features

- 📦 **Inventory Management** — Add, update, delete products with stock tracking
- 🛒 **Sales Transactions** — Record sales, auto-decrement stock, track customers
- 📊 **Analytics Dashboard** — Revenue summary, top products, daily sales trends
- ⚠️ **Low Stock Alerts** — Automatic alerts when stock drops below 10 units
- 🔍 **Product Search** — Real-time search across inventory
- 🌐 **REST API** — Full CRUD API for all resources

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, Vanilla JavaScript
- **API:** RESTful JSON API

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/canutex7/smart-retail-system.git
cd smart-retail-system
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the application
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

## API Endpoints

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | Get all products |
| GET | `/api/products/:id` | Get single product |
| POST | `/api/products` | Add new product |
| PUT | `/api/products/:id` | Update product |
| DELETE | `/api/products/:id` | Delete product |

### Sales
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/sales` | Get all transactions |
| POST | `/api/sales` | Record a new sale |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/summary` | Revenue & totals |
| GET | `/api/analytics/top_products` | Best selling products |
| GET | `/api/analytics/sales_by_day` | Daily sales breakdown |
| GET | `/api/analytics/low_stock` | Low stock alerts |

## Project Structure

```
smart-retail-system/
├── app.py              # Flask application & API routes
├── database.py         # Database setup & connection
├── requirements.txt    # Python dependencies
├── retail.db           # SQLite database (auto-created)
└── templates/
    └── dashboard.html  # Web dashboard UI
```

## Author

**Canute Fernandes**  
[GitHub](https://github.com/canutex7) | [LinkedIn](https://linkedin.com/in/canutef7)
