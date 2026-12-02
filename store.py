import sqlite3
from datetime import datetime

DB_FILE = "tickets.db"


def _connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT,
                customer_name TEXT,
                customer_email TEXT,
                message TEXT,
                category TEXT,
                urgency TEXT,
                summary TEXT,
                reply TEXT,
                status TEXT
            )
            """
        )


def add_ticket(name, email, message, category, urgency, summary, reply, status):
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO tickets
            (created_at, customer_name, customer_email, message,
             category, urgency, summary, reply, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now().strftime("%d %b %Y, %H:%M"),
                name, email, message, category, urgency, summary, reply, status,
            ),
        )
        return cur.lastrowid


def get_tickets():
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def update_ticket(ticket_id, reply, status):
    with _connect() as conn:
        conn.execute(
            "UPDATE tickets SET reply = ?, status = ? WHERE id = ?",
            (reply, status, ticket_id),
        )


def clear_all():
    with _connect() as conn:
        conn.execute("DELETE FROM tickets")
