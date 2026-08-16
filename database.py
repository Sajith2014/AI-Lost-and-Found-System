import sqlite3

def create_database():

    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        college_email TEXT UNIQUE,
        roll_number TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lost_items(
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item_name TEXT,
        description TEXT,
        location TEXT,
        image_path TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS found_items(
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item_name TEXT,
        description TEXT,
        location TEXT,
        image_path TEXT
    )
    """)

    conn.commit()
    conn.close()

    print("Database tables created successfully!")

create_database()

def add_user(name, college_email, roll_number, password):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users(name, college_email, roll_number, password)
        VALUES (?, ?, ?, ?)
        """,
        (name, college_email, roll_number, password)
    )

    conn.commit()
    conn.close()

def login_user(college_email, roll_number, password):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM users
        WHERE college_email=? AND roll_number=? AND password=?
        """,
        (college_email, roll_number, password)
    )

    user = cursor.fetchone()

    conn.close()

    return user  

def add_lost_item(item_name, description, location, image_path):

    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO lost_items(item_name, description, location, image_path)
        VALUES (?, ?, ?, ?)
        """,
        (item_name, description, location, image_path)
    )

    conn.commit()
    conn.close()    

def add_found_item(item_name, description, location, image_path):

    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO found_items(item_name, description, location, image_path)
        VALUES (?, ?, ?, ?)
        """,
        (item_name, description, location, image_path)
    )

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def get_all_found_items():
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute("SELECT item_id, item_name, description, location, image_path FROM found_items")
    items = cursor.fetchall()
    conn.close()
    return items

def get_lost_item_by_id(item_id):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT item_id, item_name, description, location, image_path FROM lost_items WHERE item_id=?",
        (item_id,)
    )
    item = cursor.fetchone()
    conn.close()
    return item

def get_all_lost_items():
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute("SELECT item_id, item_name, description, location, image_path FROM lost_items")
    items = cursor.fetchall()
    conn.close()
    return items   

def get_all_users():
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, name, college_email, roll_number FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

def create_notifications_table():
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications(
        notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        message TEXT,
        is_read INTEGER DEFAULT 0
    )
    """)
    conn.commit()
    conn.close()

create_notifications_table()


def reset_password(college_email, roll_number, new_password):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE college_email=? AND roll_number=?",
        (college_email, roll_number)
    )
    user = cursor.fetchone()
    if user is None:
        conn.close()
        return False
    cursor.execute(
        "UPDATE users SET password=? WHERE college_email=? AND roll_number=?",
        (new_password, college_email, roll_number)
    )
    conn.commit()
    conn.close()
    return True


def add_lost_item_with_user(user_id, item_name, description, location, image_path):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO lost_items(user_id, item_name, description, location, image_path)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, item_name, description, location, image_path)
    )
    conn.commit()
    conn.close()


def get_lost_item_user_id(lost_item_id):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM lost_items WHERE item_id=?", (lost_item_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None


def create_notification(user_id, message):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notifications(user_id, message, is_read) VALUES (?, ?, 0)",
        (user_id, message)
    )
    conn.commit()
    conn.close()


def get_notifications_for_user(user_id):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT notification_id, message, is_read FROM notifications WHERE user_id=? ORDER BY notification_id DESC",
        (user_id,)
    )
    notes = cursor.fetchall()
    conn.close()
    return notes

def add_notification_column():
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE notifications ADD COLUMN related_user_id INTEGER")
    except Exception:
        pass
    conn.commit()
    conn.close()

add_notification_column()


def add_found_item_with_user(user_id, item_name, description, location, image_path):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO found_items(user_id, item_name, description, location, image_path) VALUES (?, ?, ?, ?, ?)",
        (user_id, item_name, description, location, image_path)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_user_by_id(user_id):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, name, college_email, roll_number FROM users WHERE user_id=?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row


def create_notification(user_id, message, related_user_id=None):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notifications(user_id, message, is_read, related_user_id) VALUES (?, ?, 0, ?)",
        (user_id, message, related_user_id)
    )
    conn.commit()
    conn.close()


def get_notifications_for_user(user_id):
    conn = sqlite3.connect("database/lost_found.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT notification_id, message, is_read, related_user_id FROM notifications WHERE user_id=? ORDER BY notification_id DESC",
        (user_id,)
    )
    notes = cursor.fetchall()
    conn.close()
    return notes        