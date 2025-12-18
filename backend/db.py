import sqlite3
from datetime import datetime
import os
import bcrypt

DB_PATH = "railway_mvp.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Alerts Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            machine_id TEXT,
            metric TEXT,
            value REAL,
            severity TEXT,
            details TEXT
        )
    ''')
    # Users Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT,
            role TEXT
        )
    ''')
    conn.commit()
    conn.close()

# --- Alert Functions ---
def log_alert(alert_dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO alerts (timestamp, machine_id, metric, value, severity, details)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        alert_dict['timestamp'],
        alert_dict['machine_id'],
        alert_dict['metric'],
        alert_dict['value'],
        alert_dict['severity'],
        str(alert_dict)
    ))
    conn.commit()
    conn.close()

def get_recent_alerts(limit=50):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM alerts ORDER BY id DESC LIMIT ?', (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# --- User Functions ---
def get_password_hash(password):
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password, hashed_password):
    pwd_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(pwd_bytes, hashed_bytes)

def add_user(username, password, role="Viewer"):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        hashed = get_password_hash(password)
        c.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', 
                  (username, hashed, role))
        conn.commit()
    except sqlite3.IntegrityError:
        return False # User exists
    finally:
        conn.close()
    return True

def get_user(username):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None
