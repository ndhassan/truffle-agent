"""
TartufAI — SQLite Data Access Layer.
Single source of truth for all agents and the server.
"""

import json
import os
import sqlite3
from datetime import datetime, timezone

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DATA_DIR, "tartufai.db")

_conn = None


def get_db():
    """Get or create the module-level DB connection."""
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _conn.execute("PRAGMA journal_mode=WAL")
        _conn.execute("PRAGMA foreign_keys=ON")
    return _conn


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS clients (
    client_id TEXT PRIMARY KEY,
    name TEXT,
    type TEXT,
    tier TEXT,
    city TEXT,
    country TEXT,
    contact_person TEXT,
    payment_terms TEXT,
    avg_monthly_order_eur REAL,
    payment_reliability REAL,
    relationship_since TEXT,
    total_orders INTEGER,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY,
    species TEXT,
    common_name TEXT,
    grade TEXT,
    price_per_kg TEXT,
    current_stock_g INTEGER,
    origin TEXT,
    certifications TEXT,
    season TEXT,
    export_restrictions TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    client_id TEXT,
    client_name TEXT,
    items TEXT,
    subtotal REAL,
    delivery_date TEXT,
    destination TEXT,
    special_instructions TEXT,
    status TEXT DEFAULT 'new',
    created_at TEXT,
    flags TEXT,
    agent_reasoning TEXT,
    requires_human INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS invoices (
    invoice_id TEXT PRIMARY KEY,
    order_id TEXT,
    client_id TEXT,
    client_name TEXT,
    items TEXT,
    subtotal REAL,
    discount REAL DEFAULT 0,
    tax REAL DEFAULT 0,
    shipping REAL DEFAULT 0,
    total REAL,
    payment_terms TEXT,
    issue_date TEXT,
    due_date TEXT,
    status TEXT DEFAULT 'draft',
    compliance_docs TEXT,
    agent_reasoning TEXT,
    requires_human INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id TEXT PRIMARY KEY,
    invoice_id TEXT,
    amount REAL,
    date TEXT,
    method TEXT,
    reference TEXT,
    status TEXT
);

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id TEXT PRIMARY KEY,
    name TEXT,
    type TEXT,
    zone TEXT,
    region TEXT,
    species_available TEXT,
    avg_price_per_kg TEXT,
    reliability_score REAL,
    last_delivery_date TEXT,
    certifications TEXT,
    contact_method TEXT,
    relationship_years INTEGER,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS alerts (
    id TEXT PRIMARY KEY,
    type TEXT,
    severity TEXT,
    source_agent TEXT,
    related_entity TEXT,
    summary TEXT,
    detail TEXT,
    options TEXT,
    created_at TEXT,
    status TEXT DEFAULT 'pending',
    resolution TEXT,
    resolved_at TEXT
);

CREATE TABLE IF NOT EXISTS agent_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    agent TEXT,
    action TEXT,
    order_id TEXT,
    detail TEXT,
    result TEXT,
    requires_human INTEGER DEFAULT 0,
    duration_ms INTEGER DEFAULT 0
);
"""


def init_db():
    """Create tables and seed from JSON if empty."""
    conn = get_db()
    conn.executescript(SCHEMA)
    conn.commit()

    # Seed if tables are empty
    row = conn.execute("SELECT COUNT(*) FROM clients").fetchone()
    if row[0] == 0:
        seed_from_json(conn)


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------

def _j(val):
    """Serialize a Python object to JSON string for storage."""
    if val is None:
        return None
    if isinstance(val, str):
        return val
    return json.dumps(val, ensure_ascii=False)


def _uj(val):
    """Deserialize a JSON string from storage to Python object."""
    if val is None:
        return None
    if isinstance(val, str):
        try:
            return json.loads(val)
        except (json.JSONDecodeError, ValueError):
            return val
    return val


def _row_to_dict(row):
    """Convert a sqlite3.Row to a plain dict."""
    if row is None:
        return None
    return dict(row)


def _rows_to_list(rows):
    """Convert a list of sqlite3.Row to list of dicts."""
    return [dict(r) for r in rows]


# JSON columns per table — these get auto-serialized/deserialized
_JSON_COLS = {
    "products": {"price_per_kg", "certifications", "export_restrictions"},
    "orders": {"items", "flags"},
    "invoices": {"items", "compliance_docs"},
    "suppliers": {"species_available", "avg_price_per_kg", "certifications"},
    "alerts": {"options"},
}


def _deserialize_row(table, row_dict):
    """Deserialize JSON columns in a row dict."""
    if row_dict is None:
        return None
    cols = _JSON_COLS.get(table, set())
    for col in cols:
        if col in row_dict:
            row_dict[col] = _uj(row_dict[col])
    # Convert requires_human int to bool
    if "requires_human" in row_dict:
        row_dict["requires_human"] = bool(row_dict["requires_human"])
    return row_dict


def _deserialize_rows(table, rows):
    """Deserialize JSON columns in a list of row dicts."""
    return [_deserialize_row(table, r) for r in rows]


# ---------------------------------------------------------------------------
# Seeding from JSON
# ---------------------------------------------------------------------------

def seed_from_json(conn):
    """Load data/*.json into SQLite tables."""
    _seed_clients(conn)
    _seed_products(conn)
    _seed_orders(conn)
    _seed_invoices(conn)
    _seed_payments(conn)
    _seed_suppliers(conn)
    _seed_agent_log(conn)
    conn.commit()
    print(f"[DB] Seeded from JSON files in {DATA_DIR}")


def _seed_clients(conn):
    try:
        data = _load_json("clients.json")
        for c in data.get("clients", []):
            conn.execute(
                "INSERT OR IGNORE INTO clients VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (c["client_id"], c.get("name"), c.get("type"), c.get("tier"),
                 c.get("city"), c.get("country"), c.get("contact_person"),
                 c.get("payment_terms"), c.get("avg_monthly_order_eur"),
                 c.get("payment_reliability"), c.get("relationship_since"),
                 c.get("total_orders"), c.get("notes"))
            )
    except Exception as e:
        print(f"[DB] Warning: could not seed clients: {e}")


def _seed_products(conn):
    try:
        data = _load_json("catalog.json")
        for p in data.get("products", []):
            conn.execute(
                "INSERT OR IGNORE INTO products VALUES (?,?,?,?,?,?,?,?,?,?)",
                (p["product_id"], p.get("species"), p.get("common_name"),
                 p.get("grade"), _j(p.get("price_per_kg")),
                 p.get("current_stock_g"), p.get("origin"),
                 _j(p.get("certifications")), p.get("season"),
                 _j(p.get("export_restrictions")))
            )
    except Exception as e:
        print(f"[DB] Warning: could not seed products: {e}")


def _seed_orders(conn):
    try:
        data = _load_json("orders.json")
        for o in data.get("orders", []):
            conn.execute(
                """INSERT OR IGNORE INTO orders
                   (order_id, client_id, client_name, items, subtotal,
                    delivery_date, destination, special_instructions,
                    status, created_at, flags, agent_reasoning, requires_human)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (o["order_id"], o.get("client_id"), o.get("client_name"),
                 _j(o.get("items")), o.get("subtotal"),
                 o.get("delivery_date"), o.get("destination"),
                 o.get("special_instructions"), o.get("status", "new"),
                 o.get("created_at"), _j(o.get("flags")),
                 o.get("agent_reasoning"), int(o.get("requires_human", False)))
            )
    except Exception as e:
        print(f"[DB] Warning: could not seed orders: {e}")


def _seed_invoices(conn):
    try:
        data = _load_json("invoices.json")
        for inv in data.get("invoices", []):
            conn.execute(
                """INSERT OR IGNORE INTO invoices
                   (invoice_id, order_id, client_id, client_name, items,
                    subtotal, discount, tax, shipping, total, payment_terms,
                    issue_date, due_date, status, compliance_docs,
                    agent_reasoning, requires_human)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (inv["invoice_id"], inv.get("order_id"), inv.get("client_id"),
                 inv.get("client_name"), _j(inv.get("items")),
                 inv.get("subtotal"), inv.get("discount", 0),
                 inv.get("tax", 0), inv.get("shipping", 0), inv.get("total"),
                 inv.get("payment_terms"), inv.get("issue_date"),
                 inv.get("due_date"), inv.get("status", "draft"),
                 _j(inv.get("compliance_docs")), inv.get("agent_reasoning"),
                 int(inv.get("requires_human", False)))
            )
    except Exception as e:
        print(f"[DB] Warning: could not seed invoices: {e}")


def _seed_payments(conn):
    try:
        data = _load_json("payments.json")
        for p in data.get("payments", []):
            conn.execute(
                "INSERT OR IGNORE INTO payments VALUES (?,?,?,?,?,?,?)",
                (p["payment_id"], p.get("invoice_id"), p.get("amount"),
                 p.get("date"), p.get("method"), p.get("reference"),
                 p.get("status"))
            )
    except Exception as e:
        print(f"[DB] Warning: could not seed payments: {e}")


def _seed_suppliers(conn):
    try:
        data = _load_json("suppliers.json")
        for s in data.get("suppliers", []):
            conn.execute(
                "INSERT OR IGNORE INTO suppliers VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (s["supplier_id"], s.get("name"), s.get("type"),
                 s.get("zone"), s.get("region"),
                 _j(s.get("species_available")), _j(s.get("avg_price_per_kg")),
                 s.get("reliability_score"), s.get("last_delivery_date"),
                 _j(s.get("certifications")), s.get("contact_method"),
                 s.get("relationship_years"), s.get("notes"))
            )
    except Exception as e:
        print(f"[DB] Warning: could not seed suppliers: {e}")


def _seed_agent_log(conn):
    try:
        data = _load_json("agent_log.json")
        for entry in data.get("log", []):
            conn.execute(
                """INSERT INTO agent_log
                   (timestamp, agent, action, order_id, detail, result,
                    requires_human, duration_ms)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (entry.get("timestamp"), entry.get("agent"),
                 entry.get("action"), entry.get("order_id"),
                 entry.get("detail"), entry.get("result"),
                 int(entry.get("requires_human", False)),
                 entry.get("duration_ms", 0))
            )
    except Exception as e:
        print(f"[DB] Warning: could not seed agent_log: {e}")


def _load_json(filename):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath) as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Clients
# ---------------------------------------------------------------------------

def get_clients(conn=None):
    conn = conn or get_db()
    rows = conn.execute("SELECT * FROM clients").fetchall()
    return _rows_to_list(rows)


def get_client(client_id, conn=None):
    conn = conn or get_db()
    row = conn.execute("SELECT * FROM clients WHERE client_id=?", (client_id,)).fetchone()
    return _row_to_dict(row)


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

def get_products(conn=None):
    conn = conn or get_db()
    rows = conn.execute("SELECT * FROM products").fetchall()
    return _deserialize_rows("products", _rows_to_list(rows))


def get_product(product_id, conn=None):
    conn = conn or get_db()
    row = conn.execute("SELECT * FROM products WHERE product_id=?", (product_id,)).fetchone()
    return _deserialize_row("products", _row_to_dict(row))


def decrement_stock(product_id, quantity_g, conn=None):
    """Decrement stock for a product. Returns new stock level."""
    conn = conn or get_db()
    conn.execute(
        "UPDATE products SET current_stock_g = MAX(0, current_stock_g - ?) WHERE product_id=?",
        (quantity_g, product_id)
    )
    conn.commit()
    row = conn.execute("SELECT current_stock_g FROM products WHERE product_id=?", (product_id,)).fetchone()
    return row[0] if row else 0


def get_stock(product_id, conn=None):
    """Get current stock for a product."""
    conn = conn or get_db()
    row = conn.execute("SELECT current_stock_g FROM products WHERE product_id=?", (product_id,)).fetchone()
    return row[0] if row else 0


def add_stock(product_id, quantity_g, conn=None):
    """Add stock (production intake). Returns new stock level."""
    conn = conn or get_db()
    conn.execute(
        "UPDATE products SET current_stock_g = current_stock_g + ? WHERE product_id=?",
        (quantity_g, product_id)
    )
    conn.commit()
    row = conn.execute("SELECT current_stock_g FROM products WHERE product_id=?", (product_id,)).fetchone()
    return row[0] if row else 0


def update_product_price(product_id, price_per_kg, conn=None):
    """Update the price_per_kg JSON for a product."""
    conn = conn or get_db()
    conn.execute(
        "UPDATE products SET price_per_kg=? WHERE product_id=?",
        (_j(price_per_kg), product_id)
    )
    conn.commit()


def get_dashboard_stats(conn=None):
    """Get KPI stats for the dashboard."""
    conn = conn or get_db()
    total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    total_clients = conn.execute("SELECT COUNT(DISTINCT client_id) FROM orders").fetchone()[0]
    pending_alerts = conn.execute("SELECT COUNT(*) FROM alerts WHERE status='pending'").fetchone()[0]

    # Revenue = sum of paid invoice totals
    row = conn.execute("SELECT COALESCE(SUM(total), 0) FROM invoices WHERE status='paid'").fetchone()
    revenue_paid = row[0]

    # Total invoiced (all non-draft)
    row = conn.execute("SELECT COALESCE(SUM(total), 0) FROM invoices WHERE status != 'draft'").fetchone()
    revenue_total = row[0]

    # Overdue
    row = conn.execute("SELECT COALESCE(SUM(total), 0) FROM invoices WHERE status IN ('overdue', 'overdue_critical')").fetchone()
    overdue_total = row[0]

    # Orders by status
    status_rows = conn.execute("SELECT status, COUNT(*) FROM orders GROUP BY status").fetchall()
    orders_by_status = {r[0]: r[1] for r in status_rows}

    return {
        "total_orders": total_orders,
        "total_clients": total_clients,
        "pending_alerts": pending_alerts,
        "revenue_paid": round(revenue_paid, 2),
        "revenue_total": round(revenue_total, 2),
        "overdue_total": round(overdue_total, 2),
        "orders_by_status": orders_by_status,
    }


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

def get_orders(status=None, conn=None):
    conn = conn or get_db()
    if status:
        rows = conn.execute("SELECT * FROM orders WHERE status=? ORDER BY created_at DESC", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM orders ORDER BY created_at DESC").fetchall()
    return _deserialize_rows("orders", _rows_to_list(rows))


def get_order(order_id, conn=None):
    conn = conn or get_db()
    row = conn.execute("SELECT * FROM orders WHERE order_id=?", (order_id,)).fetchone()
    return _deserialize_row("orders", _row_to_dict(row))


def upsert_order(order_dict, conn=None):
    """Insert or update an order."""
    conn = conn or get_db()
    conn.execute(
        """INSERT OR REPLACE INTO orders
           (order_id, client_id, client_name, items, subtotal,
            delivery_date, destination, special_instructions,
            status, created_at, flags, agent_reasoning, requires_human)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (order_dict["order_id"], order_dict.get("client_id"),
         order_dict.get("client_name"), _j(order_dict.get("items")),
         order_dict.get("subtotal"), order_dict.get("delivery_date"),
         order_dict.get("destination"), order_dict.get("special_instructions"),
         order_dict.get("status", "new"), order_dict.get("created_at"),
         _j(order_dict.get("flags")), order_dict.get("agent_reasoning"),
         int(order_dict.get("requires_human", False)))
    )
    conn.commit()


def update_order_status(order_id, status, conn=None):
    conn = conn or get_db()
    conn.execute("UPDATE orders SET status=? WHERE order_id=?", (status, order_id))
    conn.commit()


# ---------------------------------------------------------------------------
# Invoices
# ---------------------------------------------------------------------------

def get_invoices(status=None, conn=None):
    conn = conn or get_db()
    if status:
        rows = conn.execute("SELECT * FROM invoices WHERE status=? ORDER BY issue_date DESC", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM invoices ORDER BY issue_date DESC").fetchall()
    return _deserialize_rows("invoices", _rows_to_list(rows))


def get_invoice(invoice_id, conn=None):
    conn = conn or get_db()
    row = conn.execute("SELECT * FROM invoices WHERE invoice_id=?", (invoice_id,)).fetchone()
    return _deserialize_row("invoices", _row_to_dict(row))


def get_invoice_by_order(order_id, conn=None):
    conn = conn or get_db()
    row = conn.execute("SELECT * FROM invoices WHERE order_id=?", (order_id,)).fetchone()
    return _deserialize_row("invoices", _row_to_dict(row))


def upsert_invoice(invoice_dict, conn=None):
    conn = conn or get_db()
    conn.execute(
        """INSERT OR REPLACE INTO invoices
           (invoice_id, order_id, client_id, client_name, items,
            subtotal, discount, tax, shipping, total, payment_terms,
            issue_date, due_date, status, compliance_docs,
            agent_reasoning, requires_human)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (invoice_dict["invoice_id"], invoice_dict.get("order_id"),
         invoice_dict.get("client_id"), invoice_dict.get("client_name"),
         _j(invoice_dict.get("items")), invoice_dict.get("subtotal"),
         invoice_dict.get("discount", 0), invoice_dict.get("tax", 0),
         invoice_dict.get("shipping", 0), invoice_dict.get("total"),
         invoice_dict.get("payment_terms"), invoice_dict.get("issue_date"),
         invoice_dict.get("due_date"), invoice_dict.get("status", "draft"),
         _j(invoice_dict.get("compliance_docs")),
         invoice_dict.get("agent_reasoning"),
         int(invoice_dict.get("requires_human", False)))
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Payments
# ---------------------------------------------------------------------------

def get_payments(conn=None):
    conn = conn or get_db()
    rows = conn.execute("SELECT * FROM payments ORDER BY date DESC").fetchall()
    return _rows_to_list(rows)


# ---------------------------------------------------------------------------
# Suppliers
# ---------------------------------------------------------------------------

def get_suppliers(conn=None):
    conn = conn or get_db()
    rows = conn.execute("SELECT * FROM suppliers").fetchall()
    return _deserialize_rows("suppliers", _rows_to_list(rows))


# ---------------------------------------------------------------------------
# Alerts
# ---------------------------------------------------------------------------

def get_alerts(status="pending", conn=None):
    conn = conn or get_db()
    if status:
        rows = conn.execute("SELECT * FROM alerts WHERE status=? ORDER BY created_at DESC", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM alerts ORDER BY created_at DESC").fetchall()
    return _deserialize_rows("alerts", _rows_to_list(rows))


def create_alert(alert_dict, conn=None):
    """Create a new alert. Returns the alert with its ID."""
    conn = conn or get_db()
    # Generate ID
    row = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()
    alert_id = alert_dict.get("id") or f"ALT-{row[0] + 1:03d}"
    alert_dict["id"] = alert_id

    conn.execute(
        """INSERT OR IGNORE INTO alerts
           (id, type, severity, source_agent, related_entity,
            summary, detail, options, created_at, status, resolution, resolved_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (alert_id, alert_dict.get("type"), alert_dict.get("severity"),
         alert_dict.get("source_agent"), alert_dict.get("related_entity"),
         alert_dict.get("summary"), alert_dict.get("detail"),
         _j(alert_dict.get("options")), alert_dict.get("created_at"),
         alert_dict.get("status", "pending"), alert_dict.get("resolution"),
         alert_dict.get("resolved_at"))
    )
    conn.commit()
    return alert_dict


def resolve_alert(alert_id, decision, conn=None):
    """Resolve an alert. Returns the updated alert."""
    conn = conn or get_db()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + "Z"
    conn.execute(
        "UPDATE alerts SET status='resolved', resolution=?, resolved_at=? WHERE id=?",
        (decision, now, alert_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM alerts WHERE id=?", (alert_id,)).fetchone()
    return _deserialize_row("alerts", _row_to_dict(row))


def delete_alerts_for_entity(entity_id, conn=None):
    """Delete pending alerts for a specific entity."""
    conn = conn or get_db()
    conn.execute("DELETE FROM alerts WHERE related_entity=? AND status='pending'", (entity_id,))
    conn.commit()


# ---------------------------------------------------------------------------
# Agent Log
# ---------------------------------------------------------------------------

def append_log(entry, conn=None):
    conn = conn or get_db()
    conn.execute(
        """INSERT INTO agent_log
           (timestamp, agent, action, order_id, detail, result,
            requires_human, duration_ms)
           VALUES (?,?,?,?,?,?,?,?)""",
        (entry.get("timestamp"), entry.get("agent"),
         entry.get("action"), entry.get("order_id"),
         entry.get("detail"), entry.get("result"),
         int(entry.get("requires_human", False)),
         entry.get("duration_ms", 0))
    )
    conn.commit()


def get_log(limit=50, conn=None):
    conn = conn or get_db()
    rows = conn.execute(
        "SELECT * FROM agent_log ORDER BY timestamp DESC LIMIT ?", (limit,)
    ).fetchall()
    result = _rows_to_list(rows)
    for r in result:
        if "requires_human" in r:
            r["requires_human"] = bool(r["requires_human"])
    return result


# ---------------------------------------------------------------------------
# ID generation
# ---------------------------------------------------------------------------

def generate_id(prefix, table, conn=None):
    """Generate next sequential ID like ORD-2026-0148."""
    conn = conn or get_db()
    year = datetime.now().year

    # Get max existing ID number
    if table == "orders":
        col, tbl = "order_id", "orders"
    elif table == "invoices":
        col, tbl = "invoice_id", "invoices"
    elif table == "alerts":
        col, tbl = "id", "alerts"
    elif table == "payments":
        col, tbl = "payment_id", "payments"
    else:
        col, tbl = "id", table

    rows = conn.execute(f"SELECT {col} FROM {tbl}").fetchall()
    existing = [r[0] for r in rows if r[0]]

    nums = []
    for id_str in existing:
        try:
            nums.append(int(id_str.split("-")[-1]))
        except (ValueError, IndexError):
            pass

    next_num = (max(nums) + 1) if nums else 1
    return f"{prefix}-{year}-{next_num:04d}"


# ---------------------------------------------------------------------------
# Reset (for testing)
# ---------------------------------------------------------------------------

def reset_db():
    """Drop and recreate all tables, re-seed from JSON."""
    global _conn
    if _conn:
        _conn.close()
        _conn = None
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()
