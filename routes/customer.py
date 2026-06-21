"""
Routes for customer actions.
"""

from flask import Blueprint, request, jsonify, session
from database import get_db
import json
import uuid
import datetime

customer_bp = Blueprint('customer', __name__, url_prefix='/api')

def login_required(func):
    def wrapper(*args, **kwargs):
        if 'user_role' not in session or session['user_role'] != 'customer':
            return jsonify({"success": False, "error": "Unauthorized"}), 401
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@customer_bp.route('/restaurants', methods=['GET'])
def get_restaurants():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM restaurants")
    restaurants = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jsonify({"success": True, "data": restaurants})

@customer_bp.route('/restaurants/<id>', methods=['GET'])
def get_restaurant(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM restaurants WHERE id = ?", (id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return jsonify({"success": True, "data": dict(row)})
    return jsonify({"success": False, "error": "Not found"}), 404

@customer_bp.route('/restaurants/<id>/menu', methods=['GET'])
def get_menu(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM menu_items WHERE restaurant_id = ? AND is_available = 1", (id,))
    menu = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jsonify({"success": True, "data": menu})

@customer_bp.route('/search', methods=['GET'])
def search():
    query = request.args.get('q', '').lower()
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM restaurants WHERE LOWER(name) LIKE ? OR LOWER(cuisine) LIKE ?", (f'%{query}%', f'%{query}%'))
    restaurants = [dict(row) for row in cur.fetchall()]
    
    cur.execute("SELECT * FROM menu_items WHERE LOWER(name) LIKE ? AND is_available = 1", (f'%{query}%',))
    dishes = [dict(row) for row in cur.fetchall()]
    
    conn.close()
    return jsonify({"success": True, "data": {"restaurants": restaurants, "dishes": dishes}})

@customer_bp.route('/cart/validate-promo', methods=['POST'])
def validate_promo():
    data = request.json
    code = data.get('code')
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM promos WHERE code = ? AND is_active = 1", (code,))
    promo = cur.fetchone()
    conn.close()
    
    if promo:
        return jsonify({"success": True, "data": dict(promo)})
    return jsonify({"success": False, "error": "Invalid promo code"})

@customer_bp.route('/orders', methods=['POST'])
@login_required
def place_order():
    data = request.json
    cart = data.get('items', [])
    rest_id = data.get('restaurant_id')
    promo_code = data.get('promo_code')
    address = data.get('address', session.get('user_address', 'Default Address'))
    
    if not cart or not rest_id:
        return jsonify({"success": False, "error": "Invalid order data"})
        
    conn = get_db()
    cur = conn.cursor()
    
    # Calculate totals
    subtotal = sum(item['price'] * item['qty'] for item in cart)
    delivery_fee = 40.0
    tax = subtotal * 0.05
    discount = 0.0
    
    if promo_code:
        cur.execute("SELECT * FROM promos WHERE code = ? AND is_active = 1", (promo_code,))
        promo = cur.fetchone()
        if promo:
            if promo['type'] == 'percent':
                discount = subtotal * promo['value']
            elif promo['type'] == 'flat':
                discount = promo['value']
            elif promo['type'] == 'delivery':
                delivery_fee = 0
                discount = 40.0
                
    total = sum([subtotal, delivery_fee, tax]) - discount
    order_id = "ORD" + str(uuid.uuid4().hex[:6]).upper()
    
    cur.execute("SELECT name FROM restaurants WHERE id = ?", (rest_id,))
    r_name = cur.fetchone()['name']
    
    cur.execute("""
        INSERT INTO orders 
        (id, customer_email, restaurant_id, restaurant_name, items_json, subtotal, delivery_fee, tax, discount, total, delivery_address, promo_used)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (order_id, session['user_email'], rest_id, r_name, json.dumps(cart), subtotal, delivery_fee, tax, discount, total, address, promo_code))
    
    # Update restaurant orders count
    cur.execute("UPDATE restaurants SET total_orders = total_orders + 1, revenue = revenue + ? WHERE id = ?", (total, rest_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "data": {"order_id": order_id}})

@customer_bp.route('/orders/my', methods=['GET'])
@login_required
def get_my_orders():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE customer_email = ? ORDER BY created_at DESC", (session['user_email'],))
    orders = []
    for row in cur.fetchall():
        o = dict(row)
        o['items'] = json.loads(o['items_json'])
        orders.append(o)
    conn.close()
    return jsonify({"success": True, "data": orders})

@customer_bp.route('/orders/<id>', methods=['GET'])
@login_required
def get_order(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE id = ? AND customer_email = ?", (id, session['user_email']))
    row = cur.fetchone()
    conn.close()
    
    if row:
        o = dict(row)
        o['items'] = json.loads(o['items_json'])
        return jsonify({"success": True, "data": o})
    return jsonify({"success": False, "error": "Order not found"}), 404
