# How to view database data (RoomiAI)

## 1. Python script (any DB – SQLite or PostgreSQL)

From the **backend** folder:

```bash
cd roomiai/backend
python3 inspect_db.py
```

Prints users, properties, and roommates from the same DB the app uses (`DATABASE_URL` / default `roomiai.db`).

---

## 2. SQLite (default) – command line

If you use the default SQLite file:

```bash
cd roomiai/backend
sqlite3 roomiai.db
```

Then run SQL, for example:

```sql
.tables
SELECT * FROM users;
SELECT id, title, city, price FROM properties;
.quit
```

Install sqlite3 if needed: `sudo apt install sqlite3` (Linux).

---

## 3. SQLite – GUI

- **DB Browser for SQLite**: https://sqlitebrowser.org/  
  Open `roomiai/backend/roomiai.db` to browse and run queries.

---

## 4. PostgreSQL – command line

If you set `DATABASE_URL` to PostgreSQL:

```bash
psql -U postgres -d roomiai -c "SELECT id, title, city, price FROM properties;"
```

Or open an interactive session:

```bash
psql -U postgres -d roomiai
```

Then run SQL (e.g. `\dt` for tables, `SELECT * FROM properties;`).

---

## 5. Quick check – where is the DB?

- **SQLite (default):** File path is in `DATABASE_URL`: `sqlite:///./roomiai.db` → file is `roomiai/backend/roomiai.db` (created when the app runs and `init_db()` is called).
- **PostgreSQL:** Host/database from your `DATABASE_URL` (e.g. `localhost`, database `roomiai`).
