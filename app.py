import sqlite3
from datetime import datetime
import pandas as pd
import streamlit as st

# --- Page Configuration ---
st.set_page_config(
    page_title="Warehouse Management System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom Styling ---
st.markdown(
    """
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }
    </style>
""",
    unsafe_allow_html=True,
)

# --- Database Setup ---
DB_NAME = "warehouse_system.db"


def init_db():
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()

  # Products Table (22-24 Snack/Chips Lines)
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            stock_cartons INTEGER DEFAULT 0,
            low_stock_threshold INTEGER DEFAULT 10
        )
    """)

  # Inventory In Table
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory_in (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            quantity INTEGER,
            driver_factory TEXT,
            timestamp TEXT
        )
    """)

  # Inventory Out Table
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory_out (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            quantity INTEGER,
            representative TEXT,
            timestamp TEXT
        )
    """)

  # Gifts Table
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS gifts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            quantity INTEGER,
            receiver TEXT,
            approved_by TEXT,
            timestamp TEXT
        )
    """)

  # Damages Table
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS damages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            quantity INTEGER,
            reason TEXT,
            timestamp TEXT
        )
    """)

  # Seed initial 24 snack/chips products if table is empty
  cursor.execute("SELECT COUNT(*) FROM products")
  if cursor.fetchone()[0] == 0:
    initial_products = [
        ("Chips Classic Salt 15g", "Chips", 50, 10),
        ("Chips Chili 15g", "Chips", 40, 10),
        ("Chips Ketchup 15g", "Chips", 35, 10),
        ("Chips Cheese 15g", "Chips", 60, 10),
        ("Chips Classic Salt 40g", "Chips", 30, 8),
        ("Chips Chili 40g", "Chips", 25, 8),
        ("Chips Ketchup 40g", "Chips", 20, 8),
        ("Chips Cheese 40g", "Chips", 45, 8),
        ("Corn Puff Cheese 20g", "Snacks", 80, 15),
        ("Corn Puff Butter 20g", "Snacks", 70, 15),
        ("Tortilla Chips Nacho 60g", "Tortilla", 25, 5),
        ("Tortilla Chips Sweet Chili", "Tortilla", 15, 5),
        ("Potato Sticks Salt 50g", "Sticks", 40, 10),
        ("Potato Sticks Ketchup", "Sticks", 30, 10),
        ("Pellet Chips Mixed 30g", "Pellet", 55, 12),
        ("Ring Snack Onion 25g", "Snacks", 50, 10),
        ("Ring Snack Pizza 25g", "Snacks", 40, 10),
        ("Popcorn Butter 30g", "Popcorn", 20, 5),
        ("Popcorn Caramel 30g", "Popcorn", 18, 5),
        ("Peanuts Coated 40g", "Nuts/Snacks", 35, 8),
        ("Crackers Cheese 50g", "Crackers", 22, 6),
        ("Mini Pretzels 40g", "Snacks", 28, 6),
        ("Crispy Roll Chocolate", "Sweets/Snacks", 60, 12),
        ("Wafer Stick Hazelnut", "Sweets/Snacks", 50, 10),
    ]
    cursor.executemany(
        """
            INSERT INTO products (name, category, stock_cartons, low_stock_threshold)
            VALUES (?, ?, ?, ?)
        """,
        initial_products,
    )
    conn.commit()

  conn.close()


init_db()


# --- Database Helper Functions ---
def get_products():
  conn = sqlite3.connect(DB_NAME)
  df = pd.read_sql_query("SELECT * FROM products", conn)
  conn.close()
  return df


def update_stock(product_name, qty_change):
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute(
      """
        UPDATE products 
        SET stock_cartons = stock_cartons + ? 
        WHERE name = ?
    """,
      (qty_change, product_name),
  )
  conn.commit()
  conn.close()


# --- Sidebar Navigation ---
st.sidebar.title("📦 Warehouse System")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigation / بەڕێوەبردن",
    [
        "📊 Dashboard & Stock (داشبۆرد)",
        "📥 Inventory In (هاتنی بار)",
        "📤 Inventory Out (دەرچوونی بار)",
        "🎁 Gifts & ⚠️ Damages (هەدیە و زیانەکان)",
    ],
)

# --- Page 1: Dashboard / View Products ---
if menu == "📊 Dashboard & Stock (داشبۆرد)":
  st.title("📊 Warehouse Dashboard / داشبۆردی کۆگا")
  st.markdown("ڕەوشی کۆگاکەت و بڕی کاڵاکان بە شێوەی ڕاستەقینە ببینە.")

  df_products = get_products()

  total_products = len(df_products)
  total_stock = df_products["stock_cartons"].sum()
  low_stock_df = df_products[
      df_products["stock_cartons"] <= df_products["low_stock_threshold"]
  ]

  col1, col2, col3 = st.columns(3)
  with col1:
    st.metric("Total Product Lines (جۆری بەرهەم)", total_products)
  with col2:
    st.metric("Total Stock (کۆی كارتۆن)", f"{total_stock} Cartons")
  with col3:
    st.metric("Low Stock Alerts (کەمبوونەوەی بار)", len(low_stock_df))

  st.markdown("---")

  if not low_stock_df.empty:
    st.warning("⚠️ ئاگاداری: هەندێک بەرهەم بڕەکەیان کەمبۆتەوە!")
    st.dataframe(
        low_stock_df[["name", "category", "stock_cartons", "low_stock_threshold"]],
        use_container_width=True,
    )

  st.subheader("📋 All Products Inventory / لیستی سەرجەم بەرهەمەکان")

  search_query = st.text_input(
      "🔍 Search Product (گەڕان بەدوای بەرهەم)", ""
  )
  if search_query:
    df_products = df_products[
        df_products["name"]
        .str.lower()
        .str.contains(search_query.lower(), na=False)
    ]

  st.dataframe(df_products, use_container_width=True)

# --- Page 2: Inventory In ---
elif menu == "📥 Inventory In (هاتنی بار)":
  st.title("📥 Inventory In / هاتنی بار بۆ کۆگا")
  st.markdown("تۆمارکردنی ئەو بارانەی کە لە کارگە یان دابینکەرەوە دەگەن.")

  df_products = get_products()
  product_list = df_products["name"].tolist()

  with st.form("inventory_in_form"):
    selected_product = st.selectbox(
        "Select Product (دیاریکردنی بەرهەم)", product_list
    )
    quantity = st.number_input(
        "Quantity in Cartons (بڕ بە كارتۆن)", min_value=1, value=10, step=1
    )
    driver_factory = st.text_input(
        "Driver / Factory Name (ناوی شۆفێر / کارگە)"
    )

    submitted = st.form_submit_button("Save Entry (تۆمارکردن)")

    if submitted:
      if not driver_factory.strip():
        st.error("تکایە ناوی شۆفێر یان کارگە بنووسە.")
      else:
        update_stock(selected_product, quantity)

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            """
                INSERT INTO inventory_in (product_name, quantity, driver_factory, timestamp)
                VALUES (?, ?, ?, ?)
            """,
            (
                selected_product,
                quantity,
                driver_factory,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
        conn.close()

        st.success(
            f"بەسەرکەوتوویی {quantity} کارتۆن لە {selected_product} زیادکرا!"
        )

  st.markdown("---")
  st.subheader("Recent Inbound Logs / تۆمارە پێشووەکانی هاتن")
  conn = sqlite3.connect(DB_NAME)
  df_in = pd.read_sql_query(
      "SELECT * FROM inventory_in ORDER BY id DESC LIMIT 5", conn
  )
  conn.close()
  st.dataframe(df_in, use_container_width=True)

# --- Page 3: Inventory Out / Representative ---
elif menu == "📤 Inventory Out (دەرچوونی بار)":
  st.title("📤 Inventory Out / دەرچوونی بار بۆ مەندوب")
  st.markdown("تۆمارکردنی کاڵای دەرچوو بۆ مەندوبەکان.")

  df_products = get_products()
  product_list = df_products["name"].tolist()

  with st.form("inventory_out_form"):
    selected_product = st.selectbox(
        "Select Product (دیاریکردنی بەرهەم)", product_list
    )
    quantity = st.number_input(
        "Quantity in Cartons (بڕ بە كارتۆن)", min_value=1, value=5, step=1
    )
    representative = st.text_input(
        "Representative Name (ناوی مەندوب / فرۆشیار)"
    )

    submitted = st.form_submit_button("Confirm Dispatch (دەرچوون)")

    if submitted:
      if not representative.strip():
        st.error("تکایە ناوی مەندوب بنووسە.")
      else:
        current_stock = df_products.loc[
            df_products["name"] == selected_product, "stock_cartons"
        ].values[0]
        if quantity > current_stock:
          st.error(
              f"هەڵە: بڕی داواکراو زیاترە لە کۆگا! بڕی بەردەست: {current_stock}"
              " کارتۆن."
          )
        else:
          update_stock(selected_product, -quantity)

          conn = sqlite3.connect(DB_NAME)
          cursor = conn.cursor()
          cursor.execute(
              """
                  INSERT INTO inventory_out (product_name, quantity, representative, timestamp)
                  VALUES (?, ?, ?, ?)
              """,
              (
                  selected_product,
                  quantity,
                  representative,
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
              ),
          )
          conn.commit()
          conn.close()

          st.success(f"بەسەرکەوتوویی {quantity} کارتۆن دەرچووە!")

  st.markdown("---")
  st.subheader("Recent Outbound Logs / تۆمارە پێشووەکانی دەرچوون")
  conn = sqlite3.connect(DB_NAME)
  df_out = pd.read_sql_query(
      "SELECT * FROM inventory_out ORDER BY id DESC LIMIT 5", conn
  )
  conn.close()
  st.dataframe(df_out, use_container_width=True)

# --- Page 4: Gifts and Damages ---
elif menu == "🎁 Gifts & ⚠️ Damages (هەدیە و زیانەکان)":
  st.title("🎁 Gifts & Damages / هەدیە و زیانەکانی کۆگا")
  st.markdown("تۆمارکردنی هەدیەی ڕیکلامی یان کاڵای تێکچوو و زیانلێکەوتوو.")

  tab1, tab2 = st.tabs(["🎁 Gifts (هەدیە)", "⚠️ Damages (زیانەکان)"])

  df_products = get_products()
  product_list = df_products["name"].tolist()

  with tab1:
    st.subheader("Record Product Gift / تۆمارکردنی هەدیە")
    with st.form("gift_form"):
      g_product = st.selectbox(
          "Select Product (بەرهەم)", product_list, key="g_prod"
      )
      g_qty = st.number_input(
          "Quantity (بڕ بە کارتۆن)", min_value=1, value=1, key="g_qty"
      )
      g_receiver = st.text_input("Receiver Name (وەرگر)")
      g_approved = st.text_input("Approved By (پەسەندکراوە لەلایەن)")

      g_submit = st.form_submit_button("Save Gift (تۆمارکردنی هەدیە)")

      if g_submit:
        if not g_receiver.strip() or not g_approved.strip():
          st.error("تکایە خانەی وەرگر و پەسەندکەر پڕبکەرەوە.")
        else:
          current_stock = df_products.loc[
              df_products["name"] == g_product, "stock_cartons"
          ].values[0]
          if g_qty > current_stock:
            st.error("هەڵە: بڕی کۆگا بەردەست نییە بۆ ئەم هەدیەیە!")
          else:
            update_stock(g_product, -g_qty)
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute(
                """
                    INSERT INTO gifts (product_name, quantity, receiver, approved_by, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                """,
                (
                    g_product,
                    g_qty,
                    g_receiver,
                    g_approved,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
            conn.commit()
            conn.close()
            st.success("هەدیەکە بەسەرکەوتوویی تۆمارکرا!")

  with tab2:
    st.subheader("Record Damaged Items / تۆمارکردنی زیانەکان")
    with st.form("damage_form"):
      d_product = st.selectbox(
          "Select Product (بەرهەم)", product_list, key="d_prod"
      )
      d_qty = st.number_input(
          "Quantity (بڕ بە کارتۆن)", min_value=1, value=1, key="d_qty"
      )
      d_reason = st.text_area(
          "Reason for Damage (هۆکاری زیان گەیشتن / تێکوچوون)"
      )

      d_submit = st.form_submit_button("Save Damage (تۆمارکردنی زیان)")

      if d_submit:
        if not d_reason.strip():
          st.error("تکایە هۆکاری زیانەکە بنووسە.")
        else:
          current_stock = df_products.loc[
              df_products["name"] == d_product, "stock_cartons"
          ].values[0]
          if d_qty > current_stock:
            st.error("هەڵە: بڕی کۆگا بەردەست نییە!")
          else:
            update_stock(d_product, -d_qty)
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute(
                """
                    INSERT INTO damages (product_name, quantity, reason, timestamp)
                    VALUES (?, ?, ?, ?)
                """,
                (
                    d_product,
                    d_qty,
                    d_reason,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
            conn.commit()
            conn.close()
            st.success("زیانەکە بەسەرکەوتوویی تۆمارکرا!")

  st.markdown("---")
  col_l, col_r = st.columns(2)
  with col_l:
    st.write("**دایەن و هەدیە تازەکان**")
    conn = sqlite3.connect(DB_NAME)
    st.dataframe(
        pd.read_sql_query("SELECT * FROM gifts ORDER BY id DESC LIMIT 3", conn),
        use_container_width=True,
    )
    conn.close()

  with col_r:
    st.write("**زیانە تۆمارکراوە تازەکان**")
    conn = sqlite3.connect(DB_NAME)
    st.dataframe(
        pd.read_sql_query(
            "SELECT * FROM damages ORDER BY id DESC LIMIT 3", conn
        ),
        use_container_width=True,
    )
    conn.close()