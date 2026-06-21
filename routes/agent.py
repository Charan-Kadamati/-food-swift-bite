"""
Routes for agent actions.
"""

from flask import Blueprint, request, jsonify, session
from database import get_db
import json

agent_bp = Blueprint('agent', __name__, url_prefix='/api')

def login_required(func):
    def wrapper(*args, **kwargs):
        if 'user_role' not in session or session['user_role'] != 'agent':
            return jsonify({"success": False, "error": "Unauthorized"}), 401
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@agent_bp.route('/agent/available-orders', methods=['GET'])
@login_required
def get_available_orders():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE status IN ('Placed', 'Preparing') AND agent_email IS NULL ORDER BY created_at ASC")
    
    orders = []
    for row in cur.fetchall():
        o = dict(row)
        o['items'] = json.loads(o['items_json'])
        orders.append(o)
    conn.close()
    return jsonify({"success": True, "data": orders})

@agent_bp.route('/agent/active-order', methods=['GET'])
@login_required
def get_active_order():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE agent_email = ? AND status IN ('Preparing', 'OutForDelivery')", (session['user_email'],))
    row = cur.fetchone()
    conn.close()
    
    if row:
        o = dict(row)
        o['items'] = json.loads(o['items_json'])
        return jsonify({"success": True, "data": o})
    return jsonify({"success": True, "data": None})


@agent_bp.route('/agent/accept/<order_id>', methods=['POST'])
@login_required
def accept_order(order_id):
    conn = get_db()
    cur = conn.cursor()
    
    # Check if a non-delivered order already exists for this agent
    cur.execute("SELECT id FROM orders WHERE agent_email = ? AND status IN ('Preparing', 'OutForDelivery')", (session['user_email'],))
    if cur.fetchone():
        conn.close()
        return jsonify({"success": False, "error": "You already have an active order"})
    
    cur.execute(
        "UPDATE orders SET agent_email = ?, agent_name = ?, status = 'Preparing' WHERE id = ? AND agent_email IS NULL", 
        (session['user_email'], session['user_name'], order_id)
    )
    if cur.rowcount > 0:
        conn.commit()
        conn.close()
        return jsonify({"success": True, "data": "Order accepted"})
    
    conn.close()
    return jsonify({"success": False, "error": "Order no longer available"}), 400

@agent_bp.route('/agent/pickup/<order_id>', methods=['POST'])
@login_required
def pickup_order(order_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE orders SET status = 'OutForDelivery' WHERE id = ? AND agent_email = ?", (order_id, session['user_email']))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "data": "Order status updated to OutForDelivery"})

@agent_bp.route('/agent/deliver/<order_id>', methods=['POST'])
@login_required
def deliver_order(order_id):
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("SELECT delivery_fee FROM orders WHERE id = ? AND agent_email = ?", (order_id, session['user_email']))
    order = cur.fetchone()
    
    if order:
        fee = order['delivery_fee']
        cur.execute("UPDATE orders SET status = 'Delivered' WHERE id = ?", (order_id,))
        cur.execute("UPDATE agents SET total_deliveries = total_deliveries + 1, total_earnings = total_earnings + ? WHERE email = ?", (fee, session['user_email']))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "data": "Order delivered"})
        
    conn.close()
    return jsonify({"success": False, "error": "Invalid order"}), 400

@agent_bp.route('/agent/history', methods=['GET'])
@login_required
def get_history():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE agent_email = ? AND status = 'Delivered' ORDER BY created_at DESC", (session['user_email'],))
    
    orders = []
    for row in cur.fetchall():
        o = dict(row)
        o['items'] = json.loads(o['items_json'])
        orders.append(o)
    conn.close()
    return jsonify({"success": True, "data": orders})

@agent_bp.route('/agent/toggle-status', methods=['POST'])
@login_required
def toggle_status():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT is_online FROM agents WHERE email = ?", (session['user_email'],))
    agent = cur.fetchone()
    
    if agent:
        new_status = 0 if agent['is_online'] else 1
        cur.execute("UPDATE agents SET is_online = ? WHERE email = ?", (new_status, session['user_email']))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "data": {"is_online": new_status}})
        
    conn.close()
    return jsonify({"success": False, "error": "Agent not found"}), 404
