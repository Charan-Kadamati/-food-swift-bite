"""
Handling authentication for users (customer, agent, owner).
"""

from flask import Blueprint, request, jsonify, session
from database import get_db

auth_bp = Blueprint('auth', __name__, url_prefix='/api')

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    role = data.get('role')

    if not email or not password or not role:
        return jsonify({"success": False, "error": "Missing credentials"})

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, email, name, role FROM users WHERE email = ? AND password = ? AND role = ?",
        (email, password, role)
    )
    user = cur.fetchone()
    conn.close()

    if user:
        user_data = dict(user)
        session['user_id'] = user_data['id']
        session['user_email'] = user_data['email']
        session['user_role'] = user_data['role']
        session['user_name'] = user_data['name']
        return jsonify({"success": True, "data": user_data})
    else:
        return jsonify({"success": False, "error": "Invalid email, password, or role"})

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"success": True, "data": "Logged out successfully"})

@auth_bp.route('/me', methods=['GET'])
def me():
    if 'user_id' in session:
        return jsonify({
            "success": True,
            "data": {
                "id": session['user_id'],
                "email": session['user_email'],
                "role": session['user_role'],
                "name": session['user_name']
            }
        })
    return jsonify({"success": False, "error": "Not logged in"}), 401
