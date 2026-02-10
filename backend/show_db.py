#!/usr/bin/env python3
"""
RoomiAI CHIS - Show whole database.
Dumps all tables and rows in a readable format.
Run from backend/:  python3 show_db.py
Output: prints to stdout. Redirect to file: python3 show_db.py > db_dump.txt
"""
import os
import sys
import json
from datetime import datetime

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DATABASE_URL", "sqlite:///./roomiai.db")

from sqlalchemy import inspect, text
from database import engine, SessionLocal
from models import (
    Base,
    User,
    Property,
    PropertyImage,
    Landlord,
    Negotiation,
    Roommate,
    VibeProfile,
    Like,
    Match,
    VideoCall,
    Message,
    CompatibilityAnswer,
    ChatLog,
    RelocationOrder,
    RelocationRoute,
    Payment,
    PostedRoom,
    Connection,
)

# Map table names to model classes for ordered dump
TABLE_MODELS = [
    ("users", User),
    ("properties", Property),
    ("property_images", PropertyImage),
    ("landlords", Landlord),
    ("negotiations", Negotiation),
    ("roommates", Roommate),
    ("posted_rooms", PostedRoom),
    ("vibe_profiles", VibeProfile),
    ("likes", Like),
    ("matches", Match),
    ("connections", Connection),
    ("video_calls", VideoCall),
    ("messages", Message),
    ("compatibility_answers", CompatibilityAnswer),
    ("chat_logs", ChatLog),
    ("relocation_orders", RelocationOrder),
    ("relocation_routes", RelocationRoute),
    ("payments", Payment),
]


def serialize_value(v, max_len=40):
    if v is None:
        return ""
    if isinstance(v, datetime):
        return v.isoformat()[:19]
    if isinstance(v, (list, dict)):
        s = json.dumps(v)
        return s[:max_len] + "..." if len(s) > max_len else s
    if isinstance(v, bool):
        return "1" if v else "0"
    s = str(v)
    return s[:max_len] + "..." if len(s) > max_len else s


def dump_table(session, table_name, model, out):
    out.append("")
    out.append("=" * 80)
    out.append(f"TABLE: {table_name}")
    out.append("=" * 80)
    try:
        rows = session.query(model).all()
    except Exception as e:
        out.append(f"(skip: {e})")
        return
    if not rows:
        out.append("(0 rows)")
        return
    cols = [c.key for c in model.__table__.columns]
    # Build cell strings and column widths (min 4, max 36)
    cell_strs = []
    for row in rows:
        cell_strs.append([serialize_value(getattr(row, c, None)) for c in cols])
    widths = []
    for j, c in enumerate(cols):
        w = len(c)
        for cells in cell_strs:
            w = max(w, len(cells[j]))
        widths.append(min(max(w, 4), 36))
    # Header
    header = " | ".join(c[:widths[i]].ljust(widths[i]) for i, c in enumerate(cols))
    out.append(header)
    out.append("-" * len(header))
    for cells in cell_strs:
        out.append(" | ".join(cells[i][:widths[i]].ljust(widths[i]) for i in range(len(cols))))
    out.append(f"Total: {len(rows)} rows")


def main():
    db = SessionLocal()
    out = []
    try:
        out.append("RoomiAI CHIS - Full database dump")
        out.append(f"DATABASE_URL: {os.getenv('DATABASE_URL', 'sqlite:///./roomiai.db')}")
        out.append(f"Generated: {datetime.utcnow().isoformat()}Z")

        for table_name, model in TABLE_MODELS:
            try:
                dump_table(db, table_name, model, out)
            except Exception as e:
                out.append(f"\nTABLE {table_name}: ERROR - {e}\n")

        text_out = "\n".join(out)
        print(text_out)

        # Optional: list tables that exist in DB but we might not have in TABLE_MODELS
        try:
            insp = inspect(engine)
            db_tables = set(insp.get_table_names())
            known = set(t for t, _ in TABLE_MODELS)
            missing = db_tables - known
            if missing:
                print("\n" + "=" * 80)
                print("Other tables in DB (raw): " + ", ".join(sorted(missing)))
        except Exception:
            pass
    finally:
        db.close()


if __name__ == "__main__":
    main()
