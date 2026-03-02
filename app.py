from flask import Flask, request, jsonify, render_template
from database import init_db, get_db
import datetime

app = Flask(__name__)

# ── Init DB on startup ──────────────────────────────────────────────
with app.app_context():
    init_db()


# ── DASHBOARD ───────────────────────────────────────────────────────
@app.route('/')
def dashboard():
    return render_template('dashboard.html')


# ══════════════════════════════════════════════════════════════════════
#  PRODUCTS API
# ══════════════════════════════════════════════════════════════════════

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products, optional ?search= filter"""
    db = get_db()
    search = request.args.get('search', '')
    if search:
        products = db.execute(
            "SELECT * FROM products WHERE name LIKE ? OR category LIKE ?",
            (f'%{search}%', f'%{search}%')
        ).fetchall()
    else:
        products = db.execute("SELECT * FROM products ORDER BY name").fetchall()
    return jsonify([dict(p) for p in products])


@app.route('/api/products/<int:pid>', methods=['GET'])
def get_product(pid):
    db = get_db()
    p = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    if not p:
        return jsonify({'error': 'Product not found'}), 404
    return jsonify(dict(p))


@app.route('/api/products', methods=['POST'])
def add_product():
    """Add a new product"""
    data = request.get_json()
    required = ['name', 'price', 'stock', 'category']
    if not all(k in data for k in required):
        return jsonify({'error': f'Missing fields: {required}'}), 400

    db = get_db()
    cur = db.execute(
        "INSERT INTO products (name, price, stock, category, description) VALUES (?,?,?,?,?)",
        (data['name'], data['price'], data['stock'],
         data['category'], data.get('description', ''))
    )
    db.commit()
    return jsonify({'message': 'Product added', 'id': cur.lastrowid}), 201


@app.route('/api/products/<int:pid>', methods=['PUT'])
def update_product(pid):
    """Update product details"""
    data = request.get_json()
    db = get_db()
    p = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    if not p:
        return jsonify({'error': 'Product not found'}), 404

    db.execute(
        """UPDATE products SET name=?, price=?, stock=?, category=?, description=?
           WHERE id=?""",
        (data.get('name', p['name']),
         data.get('price', p['price']),
         data.get('stock', p['stock']),
         data.get('category', p['category']),
         data.get('description', p['description']),
         pid)
    )
    db.commit()
    return jsonify({'message': 'Product updated'})


@app.route('/api/products/<int:pid>', methods=['DELETE'])
def delete_product(pid):
    db = get_db()
    db.execute("DELETE FROM products WHERE id=?", (pid,))
    db.commit()
    return jsonify({'message': 'Product deleted'})


# ══════════════════════════════════════════════════════════════════════
#  SALES / TRANSACTIONS API
# ══════════════════════════════════════════════════════════════════════

@app.route('/api/sales', methods=['GET'])
def get_sales():
    """Get all sales transactions"""
    db = get_db()
    sales = db.execute(
        """SELECT s.*, p.name as product_name
           FROM sales s JOIN products p ON s.product_id = p.id
           ORDER BY s.created_at DESC"""
    ).fetchall()
    return jsonify([dict(s) for s in sales])


@app.route('/api/sales', methods=['POST'])
def make_sale():
    """Record a sale — decrements stock automatically"""
    data = request.get_json()
    if 'product_id' not in data or 'quantity' not in data:
        return jsonify({'error': 'product_id and quantity required'}), 400

    db = get_db()
    product = db.execute(
        "SELECT * FROM products WHERE id=?", (data['product_id'],)
    ).fetchone()

    if not product:
        return jsonify({'error': 'Product not found'}), 404
    if product['stock'] < data['quantity']:
        return jsonify({'error': f'Not enough stock. Available: {product["stock"]}'}), 400

    total = product['price'] * data['quantity']

    # Record the sale
    db.execute(
        """INSERT INTO sales (product_id, quantity, total_price, customer_name)
           VALUES (?,?,?,?)""",
        (data['product_id'], data['quantity'], total,
         data.get('customer_name', 'Walk-in'))
    )
    # Decrement stock
    db.execute(
        "UPDATE products SET stock = stock - ? WHERE id=?",
        (data['quantity'], data['product_id'])
    )
    db.commit()
    return jsonify({'message': 'Sale recorded', 'total': total}), 201


# ══════════════════════════════════════════════════════════════════════
#  ANALYTICS API
# ══════════════════════════════════════════════════════════════════════

@app.route('/api/analytics/summary', methods=['GET'])
def summary():
    db = get_db()

    total_revenue = db.execute(
        "SELECT COALESCE(SUM(total_price),0) as r FROM sales"
    ).fetchone()['r']

    total_sales = db.execute(
        "SELECT COUNT(*) as c FROM sales"
    ).fetchone()['c']

    total_products = db.execute(
        "SELECT COUNT(*) as c FROM products"
    ).fetchone()['c']

    low_stock = db.execute(
        "SELECT COUNT(*) as c FROM products WHERE stock < 10"
    ).fetchone()['c']

    return jsonify({
        'total_revenue': round(total_revenue, 2),
        'total_sales': total_sales,
        'total_products': total_products,
        'low_stock_alerts': low_stock
    })


@app.route('/api/analytics/top_products', methods=['GET'])
def top_products():
    db = get_db()
    rows = db.execute(
        """SELECT p.name, SUM(s.quantity) as units_sold,
                  SUM(s.total_price) as revenue
           FROM sales s JOIN products p ON s.product_id = p.id
           GROUP BY s.product_id ORDER BY revenue DESC LIMIT 5"""
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route('/api/analytics/sales_by_day', methods=['GET'])
def sales_by_day():
    db = get_db()
    rows = db.execute(
        """SELECT DATE(created_at) as day, SUM(total_price) as revenue,
                  COUNT(*) as transactions
           FROM sales GROUP BY day ORDER BY day DESC LIMIT 14"""
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route('/api/analytics/low_stock', methods=['GET'])
def low_stock():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM products WHERE stock < 10 ORDER BY stock ASC"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


if __name__ == '__main__':
    app.run(debug=True, port=5000)
