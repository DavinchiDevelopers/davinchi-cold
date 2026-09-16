import sqlite3
import os
from datetime import datetime
from config import DB_PATH


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            phone TEXT,
            address TEXT,
            city TEXT,
            country TEXT,
            country_code TEXT,
            website TEXT,
            rating REAL,
            reviews_count INTEGER,
            source TEXT DEFAULT 'yandex',
            maps_url TEXT,
            telegram TEXT,
            email TEXT,
            instagram TEXT,
            whatsapp TEXT,
            facebook TEXT,
            opening_hours TEXT,
            status TEXT DEFAULT 'new',
            notes TEXT,
            message_text TEXT,
            message_sent_at TEXT,
            message_template TEXT,
            replied INTEGER DEFAULT 0,
            replied_at TEXT,
            deal_status TEXT DEFAULT 'none',
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            niche TEXT,
            country_codes TEXT,
            cities TEXT,
            template_key TEXT,
            total_leads INTEGER DEFAULT 0,
            sent_count INTEGER DEFAULT 0,
            replied_count INTEGER DEFAULT 0,
            deals_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER,
            campaign_id INTEGER,
            template_key TEXT,
            message_text TEXT,
            channel TEXT DEFAULT 'telegram',
            status TEXT DEFAULT 'draft',
            sent_at TEXT,
            FOREIGN KEY (lead_id) REFERENCES leads(id)
        );

        CREATE TABLE IF NOT EXISTS bot_configs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER UNIQUE,
            enabled INTEGER DEFAULT 0,
            business_name TEXT,
            city TEXT,
            category TEXT,
            working_hours TEXT DEFAULT '09:00-18:00',
            services TEXT,
            extra_prompt TEXT,
            voximplant_number TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (lead_id) REFERENCES leads(id)
        );

        CREATE TABLE IF NOT EXISTS bot_calls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER,
            caller_phone TEXT,
            duration_sec INTEGER DEFAULT 0,
            transcript TEXT,
            summary TEXT,
            appointment_name TEXT,
            appointment_phone TEXT,
            appointment_time TEXT,
            status TEXT DEFAULT 'completed',
            called_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (lead_id) REFERENCES leads(id)
        );

        CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status);
        CREATE INDEX IF NOT EXISTS idx_leads_country ON leads(country_code);
        CREATE INDEX IF NOT EXISTS idx_leads_city ON leads(city);
        CREATE INDEX IF NOT EXISTS idx_bot_calls_lead ON bot_calls(lead_id);
    """)
    # Migrations for existing DBs
    for col, typedef in [
        ("instagram", "TEXT"),
        ("whatsapp", "TEXT"),
        ("facebook", "TEXT"),
        ("opening_hours", "TEXT"),
    ]:
        try:
            c.execute(f"ALTER TABLE leads ADD COLUMN {col} {typedef}")
        except Exception:
            pass
    conn.commit()
    conn.close()


def insert_lead(data: dict) -> int:
    conn = get_conn()
    c = conn.cursor()
    fields = [
        "name", "category", "phone", "address", "city", "country",
        "country_code", "website", "rating", "reviews_count",
        "source", "maps_url", "telegram", "email",
        "instagram", "whatsapp", "facebook", "opening_hours",
    ]
    vals = {f: data.get(f) for f in fields}
    cols = ", ".join(vals.keys())
    placeholders = ", ".join(f":{k}" for k in vals.keys())
    c.execute(
        f"INSERT OR IGNORE INTO leads ({cols}) SELECT {placeholders} "
        f"WHERE NOT EXISTS (SELECT 1 FROM leads WHERE lower(trim(name))=lower(trim(:name)) AND lower(trim(city))=lower(trim(:city)))",
        vals
    )
    conn.commit()
    lead_id = c.lastrowid
    conn.close()
    return lead_id


def update_lead_status(lead_id: int, status: str, notes: str = None):
    conn = get_conn()
    c = conn.cursor()
    if notes:
        c.execute(
            "UPDATE leads SET status=?, notes=?, updated_at=datetime('now') WHERE id=?",
            (status, notes, lead_id)
        )
    else:
        c.execute(
            "UPDATE leads SET status=?, updated_at=datetime('now') WHERE id=?",
            (status, lead_id)
        )
    conn.commit()
    conn.close()


def mark_message_sent(lead_id: int, message_text: str, template_key: str):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """UPDATE leads SET
            status='contacted', message_text=?, message_template=?,
            message_sent_at=datetime('now'), updated_at=datetime('now')
           WHERE id=?""",
        (message_text, template_key, lead_id)
    )
    conn.commit()
    conn.close()


def mark_replied(lead_id: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "UPDATE leads SET replied=1, replied_at=datetime('now'), status='replied', updated_at=datetime('now') WHERE id=?",
        (lead_id,)
    )
    conn.commit()
    conn.close()


def get_leads(filters: dict = None):
    conn = get_conn()
    c = conn.cursor()
    query = "SELECT * FROM leads WHERE 1=1"
    params = []
    if filters:
        if filters.get("status"):
            query += " AND status=?"
            params.append(filters["status"])
        if filters.get("country_code"):
            query += " AND country_code=?"
            params.append(filters["country_code"])
        if filters.get("city"):
            query += " AND city LIKE ?"
            params.append(f"%{filters['city']}%")
        if filters.get("category"):
            query += " AND category LIKE ?"
            params.append(f"%{filters['category']}%")
        if filters.get("has_phone"):
            query += " AND phone IS NOT NULL AND phone != ''"
        if filters.get("no_website"):
            query += " AND (website IS NULL OR website = '')"
    query += " ORDER BY created_at DESC"
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_stats():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN status='new' THEN 1 ELSE 0 END) as new_count,
            SUM(CASE WHEN status='contacted' THEN 1 ELSE 0 END) as contacted,
            SUM(CASE WHEN status='replied' THEN 1 ELSE 0 END) as replied,
            SUM(CASE WHEN deal_status='won' THEN 1 ELSE 0 END) as deals,
            SUM(CASE WHEN phone IS NOT NULL AND phone != '' THEN 1 ELSE 0 END) as has_phone
        FROM leads
    """)
    row = dict(c.fetchone())

    c.execute("SELECT country_code, COUNT(*) as cnt FROM leads GROUP BY country_code ORDER BY cnt DESC")
    row["by_country"] = [dict(r) for r in c.fetchall()]

    c.execute("SELECT status, COUNT(*) as cnt FROM leads GROUP BY status ORDER BY cnt DESC")
    row["by_status"] = [dict(r) for r in c.fetchall()]

    conn.close()
    return row
