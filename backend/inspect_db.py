#!/usr/bin/env python3
"""
RoomiAI CHIS - Inspect database data.
Run from backend/:  python3 inspect_db.py
Uses same DATABASE_URL as the app (default: sqlite:///./roomiai.db).
"""
import os
import sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DATABASE_URL", "sqlite:///./roomiai.db")

from database import SessionLocal
from models import User, Property, Roommate

def main():
    db = SessionLocal()
    try:
        print("=== DATABASE_URL:", os.getenv("DATABASE_URL", "sqlite:///./roomiai.db"))
        print()

        users = db.query(User).limit(20).all()
        print(f"--- Users ({len(users)}) ---")
        for u in users:
            print(f"  {u.id[:8]}... | {u.email} | {u.full_name} | landlord={u.is_landlord}")
        print()

        props = db.query(Property).limit(20).all()
        print(f"--- Properties ({len(props)}) ---")
        for p in props:
            print(f"  {p.id[:8]}... | {p.title[:40]} | {p.city} | ₹{p.price} | {p.type}")
        print()

        roommates = db.query(Roommate).limit(10).all()
        print(f"--- Roommates ({len(roommates)}) ---")
        for r in roommates:
            print(f"  {r.id[:8]}... | {r.name} | {r.city} | ₹{r.budget_min}-{r.budget_max}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
