# How to run RoomiAI

Run these commands **in your own terminal** (with internet so pip can install).

## One command (SQLite – no PostgreSQL needed)

```bash
cd /home/uptiqadmin/pratham/roomiai/backend
pip3 install -r requirements.txt && python3 run.py
```

This uses **SQLite** by default (`roomiai.db` in the backend folder), creates tables, seeds sample data, and starts the server.

## Or use the shell script

```bash
cd /home/uptiqadmin/pratham/roomiai
./run.sh
```

(Same as above: install deps first if needed, then starts server with SQLite.)

## Open the app

- **Frontend:** http://127.0.0.1:8000/ui/
- **API docs:** http://127.0.0.1:8000/api/docs
- **Demo login (after seed):** `tenant@roomiai.demo` / `demo123`

## Optional: PostgreSQL

To use PostgreSQL instead of SQLite:

```bash
createdb roomiai
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/roomiai"
cd /home/uptiqadmin/pratham/roomiai/backend && python3 run.py
```

