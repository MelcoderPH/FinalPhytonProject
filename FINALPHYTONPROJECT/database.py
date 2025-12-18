import mysql.connector

# --- CONFIGURATION ---
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "Computerpartsandservices"
}


def get_connection():
    # Added safety check: If connection fails, it raises error that we must catch later
    return mysql.connector.connect(**db_config)


def initialize_db():
    try:
        # 1. CREATE DB (Connect to Localhost only first)
        conn = mysql.connector.connect(host=db_config["host"], user=db_config["user"], password=db_config["password"])
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_config['database']}")
        conn.close()

        # 2. CONNECT TO DB
        conn = get_connection()
        cursor = conn.cursor()

        # 3. USERS TABLE
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS users
                       (
                           user_id INT AUTO_INCREMENT PRIMARY KEY,
                           username VARCHAR(50) UNIQUE NOT NULL,
                           password VARCHAR(255) NOT NULL,
                           role VARCHAR(20) DEFAULT 'customer',
                           full_name VARCHAR(100)
                       )
                       """)

        # 4. PRODUCTS TABLE
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS products
                       (
                           product_id INT AUTO_INCREMENT PRIMARY KEY,
                           code VARCHAR(50) UNIQUE NOT NULL,
                           name VARCHAR(255) NOT NULL,
                           price DECIMAL(10, 2) NOT NULL,
                           stock_qty INT NOT NULL
                       )
                       """)

        # 5. SALES TABLE
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS sales
                       (
                           sale_id INT AUTO_INCREMENT PRIMARY KEY,
                           customer_id INT,
                           full_name VARCHAR(255),
                           product_id INT,
                           quantity INT,
                           total_price DECIMAL(10, 2),
                           sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                           FOREIGN KEY (customer_id) REFERENCES users(user_id),
                           FOREIGN KEY (product_id) REFERENCES products(product_id)
                       )
                       """)

        # 6. ACTIVE SERVICES TABLE
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS services
                       (
                           service_id INT AUTO_INCREMENT PRIMARY KEY,
                           customer_id INT,
                           full_name VARCHAR(255),
                           description TEXT,
                           status VARCHAR(50) DEFAULT 'Pending',
                           created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                           FOREIGN KEY (customer_id) REFERENCES users(user_id)
                       )
                       """)

        # 7. COMPLETED SERVICES TABLE
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS completed_services
                       (
                           completed_id INT AUTO_INCREMENT PRIMARY KEY,
                           customer_id INT,
                           full_name VARCHAR(255),
                           description TEXT,
                           started_at DATETIME,
                           completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                           FOREIGN KEY (customer_id) REFERENCES users(user_id)
                       )
                       """)

        # --- SEED DATA ---
        cursor.execute("SELECT * FROM users WHERE username = 'manager'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password, role, full_name) VALUES ('manager', 'admin123', 'manager', 'Store Manager')")

        cursor.execute("SELECT * FROM users WHERE username = 'user'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password, role, full_name) VALUES ('user', 'user123', 'customer', 'Juan Dela Cruz')")

        conn.commit()
        print("Database initialized successfully.")

    except Exception as e:
        print(f"DB Init Error: {e}")
    finally:
        try:
            if 'conn' in locals() and conn.is_connected():
                cursor.close()
                conn.close()
        except:
            pass


# --- AUTHENTICATION ---
def check_login(username, password):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        # Returns 4 values: ID, Role, Full Name, Username
        cursor.execute("SELECT user_id, role, full_name, username FROM users WHERE username = %s AND password = %s",
                       (username, password))
        user = cursor.fetchone()
        return user
    except Exception as e:
        print("Login Error:", e)
        return None
    finally:
        if conn and conn.is_connected():
            conn.close()


def register_user(username, password, full_name):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return False, "Username already taken"

        query = "INSERT INTO users (username, password, full_name, role) VALUES (%s, %s, %s, 'customer')"
        cursor.execute(query, (username, password, full_name))
        conn.commit()
        return True, "Success"
    except Exception as e:
        return False, str(e)
    finally:
        if conn and conn.is_connected():
            conn.close()


def get_user_id_by_name(username):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE username = %s", (username,))
        row = cursor.fetchone()
        return row[0] if row else None
    except Exception:
        return None
    finally:
        if conn and conn.is_connected():
            conn.close()


# --- INVENTORY MANAGEMENT ---
def get_products():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT product_id, code, name, price, stock_qty FROM products ORDER BY code ASC")
        rows = cursor.fetchall()
        return rows if rows else []
    except Exception as e:
        print("Get Products Error:", e)
        return []  # Return empty list so App doesn't crash
    finally:
        if conn and conn.is_connected():
            conn.close()


def add_product(code, name, price, stock):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO products (code, name, price, stock_qty) VALUES (%s, %s, %s, %s)",
                       (code, name, price, stock))
        conn.commit()
    except Exception as e:
        print(e)
    finally:
        if conn and conn.is_connected():
            conn.close()


def delete_product(pid):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE product_id = %s", (pid,))
        conn.commit()
    except Exception:
        pass
    finally:
        if conn and conn.is_connected():
            conn.close()


# --- SHOPPING / SALES ---
def checkout_cart(username, cart_items):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT user_id, full_name FROM users WHERE username = %s", (username,))
        user_row = cursor.fetchone()
        if not user_row:
            raise Exception("User not found")
        user_id, full_name = user_row

        for item in cart_items:
            cursor.execute("SELECT product_id, stock_qty, name FROM products WHERE code = %s", (item['code'],))
            prod_row = cursor.fetchone()

            if not prod_row:
                raise Exception(f"Product {item['code']} not found")

            pid, stock, pname = prod_row

            if stock < item['qty']:
                raise Exception(f"Not enough stock for {pname}")

            cursor.execute("UPDATE products SET stock_qty = stock_qty - %s WHERE product_id = %s", (item['qty'], pid))

            total_price = item['price'] * item['qty']
            cursor.execute("""
                           INSERT INTO sales (customer_id, full_name, product_id, quantity, total_price)
                           VALUES (%s, %s, %s, %s, %s)
                           """, (user_id, full_name, pid, item['qty'], total_price))

        conn.commit()
        return "Success"
    except Exception as e:
        if conn: conn.rollback()
        return str(e)
    finally:
        if conn and conn.is_connected():
            conn.close()


def get_user_sales(username):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
              SELECT s.sale_date, p.name, s.quantity, s.total_price
              FROM sales s
                       JOIN users u ON s.customer_id = u.user_id
                       JOIN products p ON s.product_id = p.product_id
              WHERE u.username = %s
              ORDER BY s.sale_date DESC \
              """
        cursor.execute(sql, (username,))
        rows = cursor.fetchall()
        return rows if rows else []
    except Exception as e:
        print("User Sales Error:", e)
        return []
    finally:
        if conn and conn.is_connected():
            conn.close()


def get_all_sales():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
              SELECT s.sale_date, s.full_name, p.name, s.quantity, s.total_price
              FROM sales s
                       JOIN products p ON s.product_id = p.product_id
              ORDER BY s.sale_date DESC \
              """
        cursor.execute(sql)
        rows = cursor.fetchall()
        return rows if rows else []
    except Exception as e:
        print("All Sales Error:", e)
        return []
    finally:
        if conn and conn.is_connected():
            conn.close()


def get_stats():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(total_price) FROM sales")
        rev = cursor.fetchone()[0] or 0
        cursor.execute("SELECT COUNT(*) FROM sales")
        cnt = cursor.fetchone()[0] or 0
        cursor.execute("SELECT SUM(stock_qty) FROM products")
        stk = cursor.fetchone()[0] or 0
        return rev, cnt, stk
    except Exception:
        return 0, 0, 0
    finally:
        if conn and conn.is_connected():
            conn.close()


# --- SERVICES ---
def book_service(username, description):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, full_name FROM users WHERE username = %s", (username,))
        row = cursor.fetchone()
        if row:
            user_id, full_name = row
            cursor.execute("INSERT INTO services (customer_id, full_name, description) VALUES (%s, %s, %s)",
                           (user_id, full_name, description))
            conn.commit()
    except Exception as e:
        print("Book Service Error:", e)
        raise e
    finally:
        if conn and conn.is_connected():
            conn.close()


def get_all_services_joined():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
              SELECT service_id, full_name, description, status
              FROM services
              ORDER BY service_id DESC \
              """
        cursor.execute(sql)
        rows = cursor.fetchall()
        return rows if rows else []
    except Exception as e:
        print("All Services Error:", e)
        return []
    finally:
        if conn and conn.is_connected():
            conn.close()


def get_user_services(username):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """
              SELECT s.service_id, s.created_at, s.description, s.status
              FROM services s
                       JOIN users u ON s.customer_id = u.user_id
              WHERE u.username = %s
              ORDER BY s.service_id DESC \
              """
        cursor.execute(sql, (username,))
        rows = cursor.fetchall()
        return rows if rows else []
    except Exception as e:
        print("User Services Error:", e)
        return []
    finally:
        if conn and conn.is_connected():
            conn.close()


def delete_service(sid):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM services WHERE service_id = %s", (sid,))
        conn.commit()
    except Exception:
        pass
    finally:
        if conn and conn.is_connected():
            conn.close()


def move_service_to_completed(service_id):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT customer_id, full_name, description, created_at FROM services WHERE service_id = %s",
                       (service_id,))
        row = cursor.fetchone()

        if row:
            cust_id, full_name, desc, start_date = row
            insert_query = "INSERT INTO completed_services (customer_id, full_name, description, started_at) VALUES (%s, %s, %s, %s)"
            cursor.execute(insert_query, (cust_id, full_name, desc, start_date))
            cursor.execute("DELETE FROM services WHERE service_id = %s", (service_id,))
            conn.commit()
            return True
        else:
            return False
    except Exception as e:
        print(f"Error moving service: {e}")
        if conn: conn.rollback()
        return False
    finally:
        if conn and conn.is_connected():
            conn.close()


def update_service_status(sid, status):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        if status == "Completed":
            if conn and conn.is_connected(): conn.close() # Close current to let helper open its own
            move_service_to_completed(sid)
        else:
            cursor.execute("UPDATE services SET status = %s WHERE service_id = %s", (status, sid))
            conn.commit()
            if conn and conn.is_connected(): conn.close()
    except Exception as e:
        print("Update Status Error:", e)
        if conn and conn.is_connected(): conn.close()


def get_completed_services():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        # Fetching: ID, Customer Name, Description, Date Started, Date Completed
        sql = """
              SELECT completed_id, full_name, description, started_at, completed_at
              FROM completed_services
              ORDER BY completed_at DESC
              """
        cursor.execute(sql)
        rows = cursor.fetchall()
        return rows if rows else []
    except Exception as e:
        print("Completed Services Error:", e)
        return []
    finally:
        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    initialize_db()