#!/usr/bin/env python3
"""
RoomiAI CHIS - Run script. Ensures DB (SQLite by default), seeds, then starts server.
Run from backend/:  python3 run.py
"""
import os
import sys
import subprocess

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_deps():
    try:
        import sqlalchemy
        import fastapi
        import uvicorn
        return True
    except ImportError as e:
        print("Missing dependency:", e)
        print("\nInstall with:")
        print("  pip3 install -r requirements.txt")
        print("Or:")
        print("  pip3 install fastapi uvicorn sqlalchemy pydantic python-jose passlib bcrypt httpx python-multipart")
        return False

def main():
    if not check_deps():
        sys.exit(1)

    os.environ.setdefault("DATABASE_URL", "sqlite:///./roomiai.db")
    os.environ.setdefault("SECRET_KEY", "roomiai-chis-secret-key-change-in-production")

    print("=== RoomiAI CHIS ===")
    print("DB:", os.environ.get("DATABASE_URL", "sqlite:///./roomiai.db"))

    from database import init_db
    init_db()
    print("DB OK")

    try:
        from seed_db import main as seed_main
        seed_main()
    except Exception as e:
        print("Seed:", e, "(skipped or already done)")

    print("Starting API on http://127.0.0.1:8000")
    print("Open: http://127.0.0.1:8000/ui/")
    print("Docs: http://127.0.0.1:8000/api/docs")
    subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

if __name__ == "__main__":
    main()
