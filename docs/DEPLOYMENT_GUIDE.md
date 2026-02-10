# RoomiAI CHIS – Deployment Guide

## Prerequisites

- Python 3.10+
- PostgreSQL 14+ (or use SQLite – no install needed)
- Node.js 18+ (optional, for serving frontend or Socket.IO)

---

## 1. Backend (FastAPI)

### 1.1 Clone and setup

```bash
cd roomiai/backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 1.2 Environment variables

Create `.env` in `backend/`:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/roomiai
SECRET_KEY=your-secret-key-change-in-production
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:5500
SQL_ECHO=false
```

### 1.3 Database

```bash
# Create database
createdb roomiai

# Initialize tables (from backend directory)
python -c "from database import init_db; init_db()"

# Seed sample data
python seed_db.py
```

### 1.4 Run server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

API: `http://localhost:8000`  
Docs: `http://localhost:8000/api/docs`

---

## 2. Frontend

### 2.1 Static files

The frontend is static HTML/CSS/JS. Serve from any web server.

**Option A – Same origin (FastAPI static)**

```python
# In main.py add:
from fastapi.staticfiles import StaticFiles
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
```

Then build frontend into `frontend/` and run FastAPI; open `http://localhost:8000`.

**Option B – Separate server**

- Place `frontend/` contents in Nginx/Apache docroot, or run `npx serve frontend` on port 3000.
- Set `ROOMIAI_API=http://localhost:8000` (or your API URL) so `js/app.js` uses the correct base URL.
- In HTML: `<script>window.ROOMIAI_API = 'http://localhost:8000';</script>` before `app.js` if needed.

### 2.2 CORS

Ensure backend `CORS_ORIGINS` includes your frontend origin (e.g. `http://localhost:3000`).

---

## 3. Production Checklist

- **PostgreSQL:** Use strong password, restrict network, backups.
- **SECRET_KEY:** Generate a long random string; never commit.
- **HTTPS:** Put API and frontend behind reverse proxy (Nginx/Caddy) with SSL.
- **Rate limiting:** Add at gateway or in FastAPI middleware.
- **WebRTC:** Configure TURN/STUN for production video calls; optional Node.js Socket.IO server for signaling.
- **Payments:** Set `STRIPE_SECRET_KEY` (or your gateway) for real payment intents.

---

## 4. Docker (optional)

Example `Dockerfile` for backend:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Run PostgreSQL via `docker-compose` if desired; set `DATABASE_URL` accordingly.

---

## 5. Evaluation / Research

- Run seed script for properties and roommates.
- Use API docs to trigger CRNE, PGRM, CHI-Bot, SRI.
- Log negotiations and matches for metrics (deal rate, vibe distribution, intent accuracy).
- See `docs/ALGORITHM_DESIGNS.md` and `docs/RESEARCH_PAPER_OUTLINE.md` for evaluation framework.
