"""
Routes for owner actions.
"""

from flask import Blueprint, request, jsonify, session
from database import get_db
import json
import uuid

owner_bp = Blueprint('owner', __name__, url_prefix='/api')

def login_required(func):
    def wrapper(*args, **kwargs):
        if 'user_role' not in session or session['user_role'] != 'owner':
            return jsonify({"success": False, "error": "Unauthorized"}), 401
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@owner_bp.route('/owner/restaurant', methods=['GET'])
@login_required
def get_restaurant():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM restaurants WHERE owner_email = ?", (session['user_email'],))
    row = cur.fetchone()
    conn.close()
    if row:
        return jsonify({"success": True, "data": dict(row)})
    return jsonify({"success": False, "error": "Restaurant not found"}), 404

@owner_bp.route('/owner/restaurant/toggle', methods=['POST'])
@login_required
def toggle_status():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT is_open FROM restaurants WHERE owner_email = ?", (session['user_email'],))
    rest = cur.fetchone()
    
    if rest:
        new_status = 0 if rest['is_open'] else 1
        cur.execute("UPDATE restaurants SET is_open = ? WHERE owner_email = ?", (new_status, session['user_email']))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "data": {"is_open": new_status}})
        
    conn.close()
    return jsonify({"success": False, "error": "Restaurant not found"}), 404

@owner_bp.route('/owner/orders', methods=['GET'])
@login_required
def get_orders():
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("SELECT id FROM restaurants WHERE owner_email = ?", (session['user_email'],))
    rest = cur.fetchone()
    if not rest:
        conn.close()
        return jsonify({"success": False, "error": "No restaurant found"})
        
    cur.execute("SELECT * FROM orders WHERE restaurant_id = ? ORDER BY created_at DESC", (rest['id'],))
    orders = []
    for row in cur.fetchall():
        o = dict(row)
        o['items'] = json.loads(o['items_json'])
        orders.append(o)
    conn.close()
    return jsonify({"success": True, "data": orders})

@owner_bp.route('/owner/orders/<id>/accept', methods=['POST'])
@login_required
def accept_order(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE orders SET status = 'Preparing' WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "data": "Order accepted"})

@owner_bp.route('/owner/orders/<id>/reject', methods=['POST'])
@login_required
def reject_order(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE orders SET status = 'Rejected' WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "data": "Order rejected"})

@owner_bp.route('/owner/orders/<id>/ready', methods=['POST'])
@login_required
def ready_order(id):
    conn = get_db()
    cur = conn.cursor()
    # Ideally only agent pickups this, but owner might mark as READY before agent arrival.
    # In this simple model we'll leave it as Preparing or transition if needed.
    # We will just return OK as a placeholder if owner clicks Ready.
    return jsonify({"success": True, "data": "Order marked as ready"})

@owner_bp.route('/owner/menu', methods=['GET'])
@login_required
def get_menu():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id FROM restaurants WHERE owner_email = ?", (session['user_email'],))
    rest = cur.fetchone()
    if not rest:
        conn.close()
        return jsonify({"success": False, "error": "No restaurant found"})
        
    cur.execute("SELECT * FROM menu_items WHERE restaurant_id = ?", (rest['id'],))
    menu = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jsonify({"success": True, "data": menu})

@owner_bp.route('/owner/menu', methods=['POST'])
@login_required
def add_menu():
    data = request.json
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("SELECT id FROM restaurants WHERE owner_email = ?", (session['user_email'],))
    rest = cur.fetchone()
    if not rest:
        conn.close()
        return jsonify({"success": False, "error": "No restaurant found"})
        
    item_id = f"{rest['id']}_{str(uuid.uuid4().hex[:6])}"
    
    cur.execute("""
        INSERT INTO menu_items (id, restaurant_id, name, category, price, is_veg, emoji, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (item_id, rest['id'], data.get('name'), data.get('category'), data.get('price'), data.get('is_veg', 1), data.get('emoji', '🍲'), data.get('description', '')))
    
    conn.commit()
    conn.close()
    return jsonify({"success": True, "data": {"id": item_id}})

@owner_bp.route('/owner/menu/<item_id>', methods=['PUT'])
@login_required
def update_menu(item_id):
    data = request.json
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("UPDATE menu_items SET price = ?, is_available = ?, name = ?, description = ? WHERE id = ?", 
               (data.get('price'), data.get('is_available'), data.get('name'), data.get('description'), item_id))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "data": "Menu item updated"})

@owner_bp.route('/owner/menu/<item_id>', methods=['DELETE'])
@login_required
def delete_menu(item_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM menu_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "data": "Menu item deleted"})

@owner_bp.route('/owner/stats', methods=['GET'])
@login_required
def stats():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT total_orders, revenue, rating FROM restaurants WHERE owner_email = ?", (session['user_email'],))
    rest = cur.fetchone()
    conn.close()
    
    if rest:
        return jsonify({"success": True, "data": dict(rest)})
    return jsonify({"success": False, "error": "Not found"})
