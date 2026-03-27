import sqlite3
import bcrypt

DATABASE_NAME = "business_users.db"
TABLE_NAME = "users_info"

def get_connection():
    return sqlite3.connect(DATABASE_NAME)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        user_id TEXT PRIMARY KEY,
        user_name TEXT NOT NULL,
        user_password TEXT NOT NULL
    )
    """)

    cursor.execute(f"""
    CREATE TRIGGER IF NOT EXISTS prevent_username_update
    BEFORE UPDATE ON {TABLE_NAME}
    FOR EACH ROW
    WHEN OLD.user_name != NEW.user_name
    BEGIN
        SELECT RAISE(FAIL, 'Username cannot be updated');
    END;
    """)
    conn.commit()
    conn.close()

def get_all_db_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table'
    """)

    tables = cursor.fetchall()
    conn.close()

    return [t[0] for t in tables]

def create_user(user_id: str, user_name: str, user_password: str):
    conn = get_connection()
    cursor = conn.cursor()

    encrypted_password = bcrypt.hashpw(
        user_password.encode("utf-8"),
        bcrypt.gensalt()
    )
    
    try:
        cursor.execute(f"""
            INSERT INTO {TABLE_NAME} (user_id, user_name, user_password)
            VALUES (?, ?, ?)
        """, (user_id, user_name, encrypted_password))

        conn.commit()

    except sqlite3.IntegrityError:
        conn.close()
        raise Exception("User ID already exists")

    except sqlite3.OperationalError as e:
        conn.close()
        if "no such table" in str(e):
            raise Exception("Table does not exist")
        else:
            raise Exception(str(e))

    conn.close()

def get_table_data(limit=10):
    """Return first `limit` rows from the users table"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT user_id, user_name, user_password
        FROM {TABLE_NAME}
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    # Return as list of dicts
    return [{"user_id": r[0], "user_name": r[1], "user_password": r[2]} for r in rows]

def update_password(user_id: str, new_password: str):
    conn = get_connection()
    cursor = conn.cursor()

    encrypted_password = bcrypt.hashpw(
        new_password.encode("utf-8"),
        bcrypt.gensalt()
    )

    cursor.execute(f"""
        UPDATE {TABLE_NAME}
        SET user_password = ?
        WHERE user_id = ?
    """, (encrypted_password, user_id))

    if cursor.rowcount == 0:
        conn.close()
        raise Exception("User not found")

    conn.commit()
    conn.close()

def delete_user_data(user_id: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(f"""
        DELETE FROM {TABLE_NAME}
        WHERE user_id = ?
    """, (user_id,))

    if cursor.rowcount == 0:
        conn.close()
        raise Exception("User not found")

    conn.commit()
    conn.close()