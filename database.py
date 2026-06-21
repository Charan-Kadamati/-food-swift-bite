"""
SwiftBite – Database initialisation & seed data.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "swiftbite.db")


def get_db():
    """Return a new connection (row_factory = sqlite3.Row for dict-like access)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist, then seed."""
    from models import TABLES

    conn = get_db()
    cur = conn.cursor()
    for table_sql in TABLES.values():
        cur.execute(table_sql)
    conn.commit()
    seed_data(conn)
    conn.close()
    print("Database initialised and seeded.")


# ──────────────────────────────────────────────
# SEED DATA
# ──────────────────────────────────────────────

def seed_data(conn):
    """Insert demo data only when tables are empty."""
    cur = conn.cursor()

    # ── Users ────────────────────────────────
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO users (email,password,name,role,phone,address) VALUES (?,?,?,?,?,?)",
            [
                ('ravi@mail.com', 'pass123', 'Ravi Kumar', 'customer', '9876543210', '14 Anna Nagar, Chennai'),
                ('priya@mail.com', 'pass123', 'Priya Sharma', 'customer', '9876543211', '88 Koramangala, Bangalore'),
                ('arjun@mail.com', 'pass123', 'Arjun Mehta', 'customer', '9876543212', '22 Bandra, Mumbai'),
                ('agent1@swift.com', 'agent123', 'Vikram Das', 'agent', '9876500001', 'Chennai'),
                ('agent2@swift.com', 'agent123', 'Suresh Raj', 'agent', '9876500002', 'Bangalore'),
                ('spice@owner.com', 'owner123', 'Ramesh Iyer', 'owner', '9876600001', 'Chennai'),
                ('pizza@owner.com', 'owner123', 'Marco DSouza', 'owner', '9876600002', 'Mumbai'),
                ('burger@owner.com', 'owner123', 'John Mathew', 'owner', '9876600003', 'Kolkata'),
                ('dragon@owner.com', 'owner123', 'Liang Wei', 'owner', '9876600004', 'Bangalore'),
                ('sushi@owner.com', 'owner123', 'Yuki Tanaka', 'owner', '9876600005', 'Hyderabad'),
                ('taco@owner.com', 'owner123', 'Carlos Mendes', 'owner', '9876600006', 'Pune'),
                ('vegan@owner.com', 'owner123', 'Meera Nair', 'owner', '9876600007', 'Bangalore'),
                ('waffle@owner.com', 'owner123', 'Sarah Thomas', 'owner', '9876600008', 'Mumbai'),
            ],
        )

    # ── Agents ───────────────────────────────
    cur.execute("SELECT COUNT(*) FROM agents")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO agents (email,name,bike_number,is_online,rating,total_deliveries,total_earnings) VALUES (?,?,?,?,?,?,?)",
            [
                ('agent1@swift.com', 'Vikram Das', 'TN-01-AB-1234', 1, 4.8, 142, 4260),
                ('agent2@swift.com', 'Suresh Raj', 'KA-05-CD-5678', 1, 4.7, 98, 2940),
            ],
        )

    # ── Restaurants ──────────────────────────
    cur.execute("SELECT COUNT(*) FROM restaurants")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO restaurants (id,name,cuisine,rating,delivery_time,min_order,owner_email,is_open,address,emoji,description,total_orders,revenue) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [
                ('r1','Spice Garden','Indian',4.5,25,150,'spice@owner.com',1,'12 Anna Salai, Chennai','🍛','Authentic North and South Indian cuisine',1240,342000),
                ('r2','Dragon Palace','Chinese',4.3,30,180,'dragon@owner.com',1,'88 MG Road, Bangalore','🐉','Traditional Chinese with Indo-Chinese twist',980,275000),
                ('r3','Pizza Fiesta','Italian',4.7,20,200,'pizza@owner.com',1,'5 Link Road, Mumbai','🍕','Wood-fired Italian pizzas and handmade pastas',2100,620000),
                ('r4','Burger Barn','American',4.2,15,120,'burger@owner.com',1,'34 Park Street, Kolkata','🍔','Smash burgers and classic American comfort food',870,198000),
                ('r5','Sushi World','Japanese',4.6,35,300,'sushi@owner.com',1,'22 Jubilee Hills, Hyderabad','🍣','Premium nigiri, rolls and Japanese mains',560,280000),
                ('r6','Taco Loco','Mexican',4.4,22,160,'taco@owner.com',1,'8 Koregaon Park, Pune','🌮','Street-style Mexican tacos burritos and nachos',740,185000),
                ('r7','The Vegan Spot','Vegan',4.8,28,200,'vegan@owner.com',0,'15 Indiranagar, Bangalore','🌿','100% plant-based bowls wraps and cold-pressed juices',430,128000),
                ('r8','Waffles & More','Breakfast',4.1,18,150,'waffle@owner.com',1,'3 Bandra West, Mumbai','🧇','All-day breakfast waffles pancakes and egg specials',690,172000),
            ],
        )

    # ── Menu Items (120 total) ───────────────
    cur.execute("SELECT COUNT(*) FROM menu_items")
    if cur.fetchone()[0] == 0:
        items = [
            # ── r1  Spice Garden ──
            ('r1_1','r1','Butter Chicken','Mains',280,450,0,'🍛',4.6,'Creamy tomato-based curry with tender chicken',1,1),
            ('r1_2','r1','Paneer Tikka','Starters',220,320,1,'🧀',4.5,'Marinated cottage cheese grilled in tandoor',0,1),
            ('r1_3','r1','Dal Makhani','Mains',180,380,1,'🫘',4.4,'Slow-cooked black lentils in buttery gravy',0,1),
            ('r1_4','r1','Chicken Biryani','Mains',320,620,0,'🍚',4.8,'Aromatic basmati rice with spiced chicken',1,1),
            ('r1_5','r1','Garlic Naan','Breads',60,180,1,'🫓',4.3,'Soft leavened bread with garlic butter',0,1),
            ('r1_6','r1','Samosa (2pc)','Starters',80,250,1,'🥟',4.2,'Crispy pastry stuffed with spiced potatoes',0,1),
            ('r1_7','r1','Mango Lassi','Drinks',90,210,1,'🥛',4.5,'Chilled yogurt drink with ripe mangoes',0,1),
            ('r1_8','r1','Gulab Jamun','Desserts',100,340,1,'🍮',4.6,'Milk-solid dumplings soaked in rose syrup',0,1),
            ('r1_9','r1','Chole Bhature','Mains',160,520,1,'🍞',4.4,'Spicy chickpea curry with fluffy fried bread',1,1),
            ('r1_10','r1','Aloo Paratha','Breads',120,390,1,'🫓',4.3,'Wheat flatbread stuffed with spiced potatoes',0,1),
            ('r1_11','r1','Palak Paneer','Mains',200,360,1,'🥬',4.4,'Cottage cheese in creamy spinach gravy',0,1),
            ('r1_12','r1','Tandoori Chicken','Starters',350,480,0,'🍗',4.7,'Half chicken marinated in yogurt roasted in tandoor',1,1),
            ('r1_13','r1','Malai Kofta','Mains',240,420,1,'🍛',4.5,'Paneer-potato balls in rich cream sauce',0,1),
            ('r1_14','r1','Masala Chai','Drinks',50,80,1,'☕',4.2,'Spiced milk tea with ginger and cardamom',0,1),
            ('r1_15','r1','Raita','Sides',60,90,1,'🥣',4.1,'Chilled yogurt dip with cucumber and cumin',0,1),
            # ── r2  Dragon Palace ──
            ('r2_1','r2','Kung Pao Chicken','Mains',280,410,0,'🌶️',4.5,'Spicy stir-fried chicken with peanuts and chilies',1,1),
            ('r2_2','r2','Veg Fried Rice','Mains',180,350,1,'🍚',4.3,'Wok-tossed rice with vegetables and soy sauce',0,1),
            ('r2_3','r2','Chicken Dumplings','Starters',220,320,0,'🥟',4.6,'Steamed dumplings stuffed with minced chicken',1,1),
            ('r2_4','r2','Hot & Sour Soup','Soups',120,180,0,'🍲',4.4,'Tangy broth with mushrooms tofu and egg',0,1),
            ('r2_5','r2','Spring Rolls','Starters',140,280,1,'🌯',4.2,'Crispy rolls stuffed with cabbage and carrots',0,1),
            ('r2_6','r2','Chilli Paneer','Mains',200,370,1,'🧀',4.4,'Indo-Chinese crispy paneer in spicy sauce',1,1),
            ('r2_7','r2','Hakka Noodles','Mains',160,400,1,'🍜',4.3,'Stir-fried noodles with mixed vegetables',0,1),
            ('r2_8','r2','Schezwan Chicken','Mains',300,430,0,'🌶️',4.5,'Fiery wok-fried chicken in Schezwan sauce',0,1),
            ('r2_9','r2','Manchurian Balls','Starters',180,290,1,'🟤',4.2,'Deep-fried veggie balls in tangy brown sauce',0,1),
            ('r2_10','r2','Sweet & Sour Pork','Mains',320,460,0,'🥩',4.4,'Tender pork in sweet and tangy glaze',0,1),
            ('r2_11','r2','Wonton Soup','Soups',140,200,0,'🍲',4.3,'Pork wontons in clear aromatic broth',0,1),
            ('r2_12','r2','Crispy Honey Chicken','Mains',280,440,0,'🍯',4.6,'Golden fried chicken glazed with honey and sesame',1,1),
            ('r2_13','r2','Tofu Stir Fry','Mains',200,290,1,'🥦',4.1,'Silken tofu with bok choy in oyster sauce',0,1),
            ('r2_14','r2','Jasmine Tea','Drinks',80,5,1,'🍵',4.4,'Fragrant hot tea scented with jasmine flowers',0,1),
            ('r2_15','r2','Fortune Cookies','Desserts',60,120,1,'🥠',4.0,'Crispy cookies with surprise fortune messages',0,1),
            # ── r3  Pizza Fiesta ──
            ('r3_1','r3','Margherita Pizza','Pizzas',250,580,1,'🍕',4.6,'Classic tomato mozzarella and fresh basil',1,1),
            ('r3_2','r3','Pepperoni Pizza','Pizzas',320,720,0,'🍕',4.7,'Loaded with spicy pepperoni and mozzarella',1,1),
            ('r3_3','r3','BBQ Chicken Pizza','Pizzas',350,740,0,'🍕',4.5,'Smoky BBQ sauce with grilled chicken and onions',0,1),
            ('r3_4','r3','Farmhouse Pizza','Pizzas',290,640,1,'🍕',4.4,'Fresh vegetables on herb-seasoned tomato base',0,1),
            ('r3_5','r3','Four Cheese Pizza','Pizzas',380,800,1,'🍕',4.8,'Mozzarella cheddar parmesan and gorgonzola',1,1),
            ('r3_6','r3','Garlic Bread','Sides',120,280,1,'🫓',4.3,'Toasted baguette with herb garlic butter',0,1),
            ('r3_7','r3','Caesar Salad','Salads',180,220,0,'🥗',4.2,'Romaine lettuce with Caesar dressing and croutons',0,1),
            ('r3_8','r3','Pasta Arrabbiata','Pastas',220,480,1,'🍝',4.4,'Penne in spicy tomato sauce with garlic',0,1),
            ('r3_9','r3','Beef Lasagna','Pastas',300,620,0,'🍝',4.6,'Layered pasta with beef ragu and bechamel',1,1),
            ('r3_10','r3','Bruschetta','Starters',140,200,1,'🍞',4.3,'Toasted bread with tomatoes basil and olive oil',0,1),
            ('r3_11','r3','Tiramisu','Desserts',160,380,0,'🍰',4.7,'Italian dessert with espresso and mascarpone',1,1),
            ('r3_12','r3','Panna Cotta','Desserts',140,280,0,'🍮',4.5,'Silky Italian cream dessert with berry coulis',0,1),
            ('r3_13','r3','Minestrone Soup','Soups',130,190,1,'🍲',4.2,'Hearty Italian vegetable and pasta soup',0,1),
            ('r3_14','r3','Calzone','Pizzas',280,660,0,'🥐',4.4,'Folded pizza stuffed with ricotta and ham',0,1),
            ('r3_15','r3','Caprese Salad','Salads',200,180,1,'🥗',4.5,'Fresh tomatoes mozzarella and basil with balsamic',0,1),
            # ── r4  Burger Barn ──
            ('r4_1','r4','Classic Smash Burger','Burgers',180,520,0,'🍔',4.4,'Smashed beef patty with lettuce tomato pickles',1,1),
            ('r4_2','r4','Double Patty Burger','Burgers',240,780,0,'🍔',4.5,'Two beef patties with double cheese and special sauce',1,1),
            ('r4_3','r4','Cheese Burst Burger','Burgers',220,640,0,'🍔',4.3,'Beef burger with molten cheese inside',0,1),
            ('r4_4','r4','Crispy Chicken Burger','Burgers',200,580,0,'🍔',4.6,'Southern fried chicken with coleslaw and pickles',1,1),
            ('r4_5','r4','Veggie Supreme Burger','Burgers',160,420,1,'🍔',4.1,'Black bean patty with avocado and chipotle mayo',0,1),
            ('r4_6','r4','Loaded Cheese Fries','Sides',140,480,1,'🍟',4.5,'Crispy fries topped with cheese sauce and jalapenos',1,1),
            ('r4_7','r4','Onion Rings','Sides',100,320,1,'🧅',4.2,'Beer-battered onion rings with dipping sauce',0,1),
            ('r4_8','r4','Chocolate Milkshake','Drinks',150,480,1,'🥤',4.6,'Thick creamy shake blended with rich chocolate',0,1),
            ('r4_9','r4','Classic Hot Dog','Mains',140,380,0,'🌭',4.0,'All-beef frankfurter in soft bun with mustard',0,1),
            ('r4_10','r4','Buffalo Wings (6pc)','Starters',220,560,0,'🍗',4.7,'Crispy wings tossed in fiery buffalo sauce',1,1),
            ('r4_11','r4','Mac & Cheese','Sides',160,440,1,'🧀',4.4,'Creamy baked macaroni with four-cheese sauce',0,1),
            ('r4_12','r4','Coleslaw','Sides',80,140,1,'🥗',4.0,'Crunchy cabbage in tangy mayo dressing',0,1),
            ('r4_13','r4','Fish Fillet Burger','Burgers',200,500,0,'🐟',4.3,'Battered fish fillet with tartar sauce and lettuce',0,1),
            ('r4_14','r4','BBQ Pork Ribs','Mains',380,820,0,'🍖',4.6,'Slow-smoked ribs glazed with bourbon BBQ sauce',1,1),
            ('r4_15','r4','Brownie Sundae','Desserts',180,520,1,'🍨',4.7,'Warm fudge brownie with vanilla ice cream',0,1),
            # ── r5  Sushi World ──
            ('r5_1','r5','Salmon Nigiri (2pc)','Nigiri',320,180,0,'🐟',4.7,'Fresh Atlantic salmon over hand-pressed sushi rice',1,1),
            ('r5_2','r5','Tuna Roll (8pc)','Rolls',280,220,0,'🍣',4.5,'Fresh tuna with cucumber and sesame',1,1),
            ('r5_3','r5','Dragon Roll','Rolls',380,340,0,'🍣',4.8,'Prawn tempura roll topped with avocado and eel sauce',1,1),
            ('r5_4','r5','Vegetable Maki (6pc)','Rolls',200,160,1,'🌿',4.2,'Cucumber avocado and pickled radish roll',0,1),
            ('r5_5','r5','Tempura Udon','Noodles',300,520,0,'🍜',4.5,'Thick wheat noodles in dashi broth with prawn tempura',0,1),
            ('r5_6','r5','Miso Soup','Soups',100,60,1,'🍲',4.4,'Fermented soybean soup with tofu and wakame',0,1),
            ('r5_7','r5','Edamame','Starters',120,140,1,'🫘',4.3,'Steamed salted young soybeans in pods',0,1),
            ('r5_8','r5','Chicken Teriyaki','Mains',350,480,0,'🍗',4.6,'Grilled chicken glazed with sweet teriyaki sauce over rice',1,1),
            ('r5_9','r5','Gyoza (6pc)','Starters',220,280,0,'🥟',4.5,'Pan-fried pork and cabbage dumplings with ponzu',1,1),
            ('r5_10','r5','Matcha Ice Cream','Desserts',140,220,1,'🍦',4.6,'Premium Japanese green tea ice cream',0,1),
            ('r5_11','r5','Tonkotsu Ramen','Noodles',320,620,0,'🍜',4.7,'Rich pork bone broth with chashu egg and noodles',1,1),
            ('r5_12','r5','California Roll (8pc)','Rolls',260,260,0,'🍣',4.4,'Crab avocado and cucumber inside-out roll',0,1),
            ('r5_13','r5','Rainbow Roll (8pc)','Rolls',400,380,0,'🌈',4.8,'California roll topped with assorted sashimi',1,1),
            ('r5_14','r5','Agedashi Tofu','Starters',180,200,1,'🟡',4.3,'Lightly battered fried tofu in dashi tsuyu broth',0,1),
            ('r5_15','r5','Matcha Green Tea','Drinks',80,10,1,'🍵',4.5,'Ceremonial grade hot matcha whisked to perfection',0,1),
            # ── r6  Taco Loco ──
            ('r6_1','r6','Beef Tacos (3pc)','Tacos',220,480,0,'🌮',4.5,'Seasoned ground beef with salsa and guacamole',1,1),
            ('r6_2','r6','Chicken Burrito','Burritos',260,620,0,'🌯',4.6,'Grilled chicken with rice beans and chipotle in flour tortilla',1,1),
            ('r6_3','r6','Veggie Quesadilla','Mains',180,420,1,'🫓',4.3,'Crispy tortilla filled with cheese and grilled peppers',0,1),
            ('r6_4','r6','Loaded Nachos','Starters',160,480,1,'🫔',4.4,'Tortilla chips with cheese jalapenos sour cream and salsa',1,1),
            ('r6_5','r6','Guacamole + Chips','Starters',140,300,1,'🥑',4.5,'House-made guacamole with fresh lime and tortilla chips',0,1),
            ('r6_6','r6','Churros (4pc)','Desserts',120,380,1,'🍩',4.4,'Fried dough with cinnamon sugar and chocolate dip',0,1),
            ('r6_7','r6','Chicken Enchiladas','Mains',240,540,0,'🌯',4.4,'Corn tortillas filled with chicken in red mole sauce',0,1),
            ('r6_8','r6','Beef Fajitas','Mains',280,580,0,'🥩',4.6,'Sizzling marinated beef strips with peppers and onions',1,1),
            ('r6_9','r6','Pico de Gallo','Sides',80,40,1,'🍅',4.2,'Fresh tomato onion cilantro and jalapeno salsa',0,1),
            ('r6_10','r6','Mexican Rice','Sides',100,260,1,'🍚',4.1,'Tomato-spiced rice with corn and herbs',0,1),
            ('r6_11','r6','Refried Beans','Sides',90,180,1,'🫘',4.0,'Creamy slow-cooked pinto beans with cumin',0,1),
            ('r6_12','r6','Fish Tacos (3pc)','Tacos',240,420,0,'🐟',4.5,'Beer-battered fish with cabbage slaw and chipotle aioli',1,1),
            ('r6_13','r6','Horchata','Drinks',90,180,1,'🥛',4.3,'Chilled rice milk drink with cinnamon and vanilla',0,1),
            ('r6_14','r6','Empanadas (2pc)','Starters',160,360,0,'🥐',4.4,'Baked pastry pockets filled with spiced beef',0,1),
            ('r6_15','r6','Elote Corn','Sides',100,220,1,'🌽',4.3,'Mexican street corn with crema cotija and chili powder',0,1),
            # ── r7  The Vegan Spot ──
            ('r7_1','r7','Acai Power Bowl','Bowls',280,420,1,'🫐',4.7,'Organic acai with banana granola and berries',1,1),
            ('r7_2','r7','Buddha Bowl','Bowls',260,480,1,'🥗',4.6,'Quinoa roasted veggies chickpeas and tahini',1,1),
            ('r7_3','r7','Avocado Toast','Breakfast',220,340,1,'🥑',4.5,'Sourdough toast with smashed avocado and microgreens',0,1),
            ('r7_4','r7','Red Lentil Curry','Mains',200,380,1,'🍛',4.4,'Coconut milk red lentil curry with turmeric rice',1,1),
            ('r7_5','r7','Rainbow Quinoa Salad','Salads',240,320,1,'🌈',4.5,'Tri-colour quinoa with roasted beets and lemon herb dressing',0,1),
            ('r7_6','r7','Green Detox Smoothie','Drinks',160,180,1,'🥤',4.3,'Spinach cucumber apple ginger and coconut water',0,1),
            ('r7_7','r7','Falafel Wrap','Mains',200,420,1,'🌯',4.6,'Crispy falafel with hummus and pickles in whole wheat wrap',1,1),
            ('r7_8','r7','Mushroom Burger','Mains',220,380,1,'🍔',4.4,'Portobello mushroom patty with cashew aioli and greens',0,1),
            ('r7_9','r7','Vegan Margherita','Mains',300,520,1,'🍕',4.3,'Sourdough base with cashew mozzarella and fresh basil',0,1),
            ('r7_10','r7','Tofu Scramble','Breakfast',180,280,1,'🍳',4.2,'Turmeric tofu scramble with bell peppers and spinach',0,1),
            ('r7_11','r7','Chia Pudding','Desserts',160,240,1,'🍮',4.5,'Overnight chia pudding with almond milk and mango compote',0,1),
            ('r7_12','r7','Raw Energy Bites','Snacks',120,180,1,'⚡',4.4,'Dates cashew and cacao energy balls 4pc',0,1),
            ('r7_13','r7','Hummus Platter','Starters',180,320,1,'🫘',4.6,'House-made hummus with olives pita and veggies',1,1),
            ('r7_14','r7','Jackfruit Tacos (3pc)','Mains',220,360,1,'🌮',4.5,'BBQ pulled jackfruit in corn tortillas with avocado slaw',0,1),
            ('r7_15','r7','Oat Milk Latte','Drinks',140,120,1,'☕',4.4,'Double shot espresso with steamed creamy oat milk',0,1),
            # ── r8  Waffles & More ──
            ('r8_1','r8','Classic Belgian Waffle','Waffles',200,480,1,'🧇',4.4,'Light and crispy waffle with maple syrup and butter',1,1),
            ('r8_2','r8','Nutella Banana Waffle','Waffles',240,620,1,'🧇',4.6,'Warm waffle with Nutella banana and whipped cream',1,1),
            ('r8_3','r8','Pancake Stack (5pc)','Pancakes',220,560,1,'🥞',4.5,'Fluffy buttermilk pancakes with berry compote and syrup',0,1),
            ('r8_4','r8','Eggs Benedict','Eggs',280,480,0,'🍳',4.5,'Poached eggs on Canadian bacon with hollandaise sauce',1,1),
            ('r8_5','r8','Avocado Omelette','Eggs',240,380,1,'🍳',4.4,'Three-egg omelette with avocado feta and sun-dried tomatoes',0,1),
            ('r8_6','r8','French Toast','Pancakes',200,460,0,'🍞',4.3,'Brioche French toast with cinnamon vanilla and fresh berries',0,1),
            ('r8_7','r8','Granola Parfait','Healthy',180,320,1,'🥣',4.4,'Layers of Greek yogurt honey granola and seasonal fruit',0,1),
            ('r8_8','r8','Smoothie Bowl','Healthy',220,360,1,'🍓',4.5,'Blended acai and strawberry with granola and fruit toppings',1,1),
            ('r8_9','r8','Bagel + Cream Cheese','Breads',160,340,1,'🥯',4.2,'Toasted sesame bagel with herbed cream cheese and capers',0,1),
            ('r8_10','r8','Strawberry Waffle','Waffles',260,540,1,'🧇',4.6,'Belgian waffle with fresh strawberries and Chantilly cream',1,1),
            ('r8_11','r8','Blueberry Muffin','Bakery',100,280,1,'🫐',4.2,'Moist muffin bursting with fresh blueberries',0,1),
            ('r8_12','r8','Butter Croissant','Bakery',120,240,1,'🥐',4.4,'Flaky all-butter croissant baked fresh every morning',0,1),
            ('r8_13','r8','Cold Brew Coffee','Drinks',160,20,1,'🧋',4.6,'18-hour steeped cold brew over ice smooth and bold',1,1),
            ('r8_14','r8','Fresh Orange Juice','Drinks',120,110,1,'🍊',4.3,'Freshly squeezed Valencia oranges',0,1),
            ('r8_15','r8','Seasonal Fruit Platter','Healthy',180,160,1,'🍉',4.1,'Assorted fresh seasonal fruits with honey and mint',0,1),
        ]
        cur.executemany(
            "INSERT INTO menu_items (id,restaurant_id,name,category,price,calories,is_veg,emoji,rating,description,is_bestseller,is_available) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            items,
        )

    # ── Promos ───────────────────────────────
    cur.execute("SELECT COUNT(*) FROM promos")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO promos (code,type,value,label,is_active) VALUES (?,?,?,?,?)",
            [
                ('SWIFTBITE20', 'percent', 0.20, '20% off entire order', 1),
                ('FIRSTORDER', 'flat', 50, 'Flat ₹50 off', 1),
                ('FREEDEL', 'delivery', 40, 'Free delivery', 1),
            ],
        )

    # ── Sample Orders ────────────────────────
    cur.execute("SELECT COUNT(*) FROM orders")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO orders (id,customer_email,restaurant_id,restaurant_name,items_json,subtotal,delivery_fee,tax,discount,total,status,agent_email,agent_name,delivery_address,promo_used,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [
                ('ORD001','ravi@mail.com','r1','Spice Garden','[{"name":"Butter Chicken","qty":1,"price":280},{"name":"Garlic Naan","qty":2,"price":60},{"name":"Mango Lassi","qty":1,"price":90}]',490,40,24.5,0,554.5,'Delivered','agent1@swift.com','Vikram Das','14 Anna Nagar, Chennai',None,'2024-01-15 19:30:00'),
                ('ORD002','priya@mail.com','r3','Pizza Fiesta','[{"name":"Four Cheese Pizza","qty":1,"price":380},{"name":"Tiramisu","qty":2,"price":160}]',700,40,35,140,635,'Delivered','agent2@swift.com','Suresh Raj','88 Koramangala, Bangalore','SWIFTBITE20','2024-01-14 13:15:00'),
                ('ORD003','arjun@mail.com','r4','Burger Barn','[{"name":"Double Patty Burger","qty":2,"price":240},{"name":"Loaded Cheese Fries","qty":1,"price":140}]',620,40,31,0,691,'Delivered','agent1@swift.com','Vikram Das','22 Bandra, Mumbai',None,'2024-01-13 21:00:00'),
            ],
        )

    conn.commit()
