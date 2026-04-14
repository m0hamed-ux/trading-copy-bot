import sqlite3
import datetime
import json
import threading

DB_FILE = 'openclaude.db'
db_lock = threading.Lock()

def _get_connection():
    # check_same_thread=False is needed since Flask (different thread) will read while Telethon writes
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    with db_lock:
        conn = _get_connection()
        cursor = conn.cursor()

        # Logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                level TEXT,
                message TEXT
            )
        ''')

        # Signals table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                raw_text TEXT,
                parsed_json TEXT,
                action TEXT,
                symbol TEXT
            )
        ''')

        # Trades table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                signal_id INTEGER,
                ticket INTEGER,
                symbol TEXT,
                action TEXT,
                volume REAL,
                entry_price REAL,
                sl REAL,
                tp REAL,
                status TEXT,
                profit REAL DEFAULT 0.0,
                FOREIGN KEY(signal_id) REFERENCES signals(id)
            )
        ''')

        conn.commit()
        conn.close()

def log(message, level="INFO"):
    print(f"[{level}] {message}")  # Still print to console
    with db_lock:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO logs (level, message) VALUES (?, ?)", (level, message))
        conn.commit()
        conn.close()

def save_signal(raw_text, parsed_json, action, symbol):
    with db_lock:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO signals (raw_text, parsed_json, action, symbol) VALUES (?, ?, ?, ?)",
            (raw_text, json.dumps(parsed_json), action, symbol)
        )
        signal_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return signal_id

def save_trade(signal_id, ticket, symbol, action, volume, entry_price, sl, tp, status):
    with db_lock:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO trades (signal_id, ticket, symbol, action, volume, entry_price, sl, tp, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (signal_id, ticket, symbol, action, volume, entry_price, sl, tp, status)
        )
        conn.commit()
        conn.close()

def update_trade_status(ticket, status, profit=0.0):
    with db_lock:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE trades SET status = ?, profit = ? WHERE ticket = ?", (status, profit, ticket))
        conn.commit()
        conn.close()

def get_recent_logs(limit=50):
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, level, message FROM logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [{"timestamp": r[0], "level": r[1], "message": r[2]} for r in rows]

def get_recent_trades(limit=50):
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, ticket, symbol, action, volume, entry_price, sl, tp, status, profit FROM trades ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [{
        "timestamp": r[0], "ticket": r[1], "symbol": r[2], "action": r[3],
        "volume": r[4], "entry_price": r[5], "sl": r[6], "tp": r[7],
        "status": r[8], "profit": r[9]
    } for r in rows]

def get_analytics():
    conn = _get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM trades")
    total_trades = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM trades WHERE status = 'OPEN'")
    open_trades = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM trades WHERE status = 'CLOSED' AND profit > 0")
    winning_trades = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM trades WHERE status = 'CLOSED'")
    closed_trades = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(profit) FROM trades WHERE status = 'CLOSED'")
    total_profit = cursor.fetchone()[0] or 0.0

    conn.close()

    win_rate = (winning_trades / closed_trades * 100) if closed_trades > 0 else 0.0

    return {
        "total_trades": total_trades,
        "open_trades": open_trades,
        "closed_trades": closed_trades,
        "winning_trades": winning_trades,
        "win_rate": round(win_rate, 2),
        "total_profit": round(total_profit, 2)
    }

# Initialize the DB tables when this module is imported
init_db()
