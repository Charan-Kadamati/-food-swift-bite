"""
SwiftBite – Flask application entry-point.
"""

from flask import Flask, render_template
from flask_cors import CORS
from database import init_db
from routes.auth import auth_bp
from routes.customer import customer_bp
from routes.agent import agent_bp
from routes.owner import owner_bp

app = Flask(__name__)
app.secret_key = 'swiftbite_secret_2024'
CORS(app, supports_credentials=True)

app.register_blueprint(auth_bp)
app.register_blueprint(customer_bp)
app.register_blueprint(agent_bp)
app.register_blueprint(owner_bp)


# ── Page routes ──────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/customer')
def customer_page():
    return render_template('customer.html')


@app.route('/agent')
def agent_page():
    return render_template('agent.html')


@app.route('/owner')
def owner_page():
    return render_template('owner.html')


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', debug=True, port=5000)
