# RoomiAI: Cognitive Housing Intelligence System (CHIS)

**RoomiAI** is a next-generation intelligent housing platform that combines:

- **CRNE** – Cognitive Rent Negotiation Engine (AI negotiation)
- **PGRM** – Personality Graph Roommate Matching (vibe score 0–100)
- **CHI-Bot** – Conversational Housing Intelligence Bot
- **SRI** – Smart Relocation Intelligence (cost & route)
- **IHOS** – Integrated Housing Operating System (Search → Match → Negotiate → Interview → Shift → Settle)

Designed for **research publication** (IEEE / Springer / Scopus), **copyright**, **patent**, **startup MVP**, and **academic projects**.

---

## Project structure

```
roomiai/
├── backend/           # FastAPI, PostgreSQL/SQLite, AI engines
│   ├── main.py        # API gateway
│   ├── models.py      # SQLAlchemy models
│   ├── database.py    # DB connection
│   ├── auth.py        # JWT
│   ├── schemas.py     # Pydantic
│   ├── ai_engine/     # CRNE, PGRM, CHI-Bot, Recommender
│   ├── negotiation_ai.py, vibe_matcher.py, recommender.py (legacy refs in ai_engine/)
│   ├── relocation.py, payment.py, video_call.py
│   └── seed_db.py     # Sample datasets
├── frontend/          # HTML, Tailwind, Glassmorphism UI
│   ├── index.html, login.html, register.html, dashboard.html
│   ├── ai-negotiation.html, roommate-match.html, video-call.html
│   ├── relocation.html, chatbot.html, cognitive-search.html
│   ├── css/style.css, js/app.js
├── docs/
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── ALGORITHM_DESIGNS.md
│   ├── API_DOCUMENTATION.md
│   ├── RESEARCH_PAPER_OUTLINE.md
│   ├── PATENT_DESCRIPTION.md
│   └── DEPLOYMENT_GUIDE.md
└── README.md
```

---

## Quick start

1. **Backend**
   ```bash
   cd backend
   python -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/roomiai
   python -c "from database import init_db; init_db()"
   python seed_db.py
   uvicorn main:app --reload --port 8000
   ```

2. **Frontend**  
   Open `frontend/index.html` in a browser (or serve with any static server). Set `window.ROOMIAI_API = 'http://localhost:8000'` if frontend is on a different origin.

3. **Demo login**  
   After seeding: `tenant@roomiai.demo` / `demo123` (or register a new account).

---

## API

- Base URL: `http://localhost:8000`
- Swagger: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

See **docs/API_DOCUMENTATION.md** for full endpoint list.

---

## Documentation

| Document | Description |
|----------|-------------|
| **SYSTEM_ARCHITECTURE.md** | High-level architecture, components, data flow |
| **ALGORITHM_DESIGNS.md** | Pseudocode and metrics for CRNE, PGRM, CHI-Bot, SRI |
| **API_DOCUMENTATION.md** | REST API reference |
| **RESEARCH_PAPER_OUTLINE.md** | IEEE/Springer-style paper outline |
| **PATENT_DESCRIPTION.md** | Patent-ready system description and claims |
| **DEPLOYMENT_GUIDE.md** | Setup, env, production, Docker |

---

## Tech stack

- **Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL/SQLite, JWT
- **Frontend:** HTML5, CSS3, Tailwind CSS, JavaScript, Glassmorphism UI
- **AI:** CRNE (negotiation), PGRM (vibe matching), CHI-Bot (NLP-style intent), SRI (relocation)
- **Video:** WebRTC signaling (offer/answer/ICE) – full peer connection with your signaling server

---

## License and rights

- Original algorithms and architecture; no reuse of existing platform code.
- © All rights reserved. Patent-pending.
- For academic use: cite RoomiAI CHIS and the research paper when published.
