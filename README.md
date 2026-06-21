# SwiftBite - Online Food Delivery App

A complete, multi-role (Customer, Agent, Owner) food delivery website, built with Python (Flask), SQLite, and Vanilla HTML/CSS/JS.

## Features

* **Customer Portal**: Browse restaurants, search for food, filter by categories, add to cart with promo codes, interactive order tracking, and AI-powered recommendations (mocked but functional on frontend).
* **Delivery Agent Portal**: Polls for available orders nearby, accept orders, complete pick-up and drop-off workflows, and tracks earnings.
* **Restaurant Owner Portal**: View live stats (revenue, ratings, order volume), toggle store status (online/offline), manage menu (add, toggle availability, delete), and manage incoming orders (Accept, Ready).
* **Database**: Complete schema containing pre-seeded data for 8 restaurants, 120 menu items, agents, sample promos, and orders.
* **Architecture**: Real API backend returning JSON, standard SPA pattern on the frontend without heavy heavy frameworks (Pure Vanilla JS).

## Getting Started

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Application**
   ```bash
   python app.py
   ```
   *The database will auto-initialise on the first run and populate with seed data.*

3. **Open the site**
   Navigate to [http://localhost:5000](http://localhost:5000)

## Demo Accounts

The login page has a "Quick Fill Demo User" button which will auto-fill credentials based on the currently selected role tab:

* **Customer**: `ravi@mail.com` (pass123)
* **Agent**: `agent1@swift.com` (agent123)
* **Owner**: `spice@owner.com` (owner123)

Enjoy SwiftBite!
