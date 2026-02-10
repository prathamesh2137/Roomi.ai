# RoomiAI: Cognitive Housing Intelligence System (CHIS)
## System Architecture Document

**Version:** 1.0  
**Classification:** Research & Patent-Ready  
**Target:** IEEE / Springer / Scopus Publication

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CLIENT WEB UI (SPA / Multi-Page)                      │
│  Dashboard | Negotiation | Roommate Match | Video Call | Relocation | Chatbot │
└─────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API GATEWAY (FastAPI)                           │
│  /auth | /properties | /roommates | /cognitive-search | /ai-negotiation      │
│  /roommate-match | /video-call | /relocation-intelligence | /chatbot         │
└─────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           COGNITIVE AI LAYER (CHIS Core)                     │
│  CRNE | PGRM | CHI-Bot | SRI | Recommendation Engine                         │
└─────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            DECISION ENGINE                                   │
│  Intent Resolution | Context Manager | Action Dispatcher                      │
└─────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         EXECUTION SERVICES                                   │
│  PostgreSQL/SQLite | WebRTC/Socket.IO | Payment Gateway                     │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Component Definitions

| Component | Full Name | Responsibility |
|-----------|-----------|----------------|
| **CRNE** | Cognitive Rent Negotiation Engine | RL-based rent negotiation, fair price prediction, counter-offer generation |
| **PGRM** | Personality Graph Roommate Matching | Personality embeddings, vibe score, graph-based compatibility |
| **CHI-Bot** | Conversational Housing Intelligence Bot | NLP intent detection, context-aware dialogue, structured decisions |
| **SRI** | Smart Relocation Intelligence | Route optimization, cost prediction, load planning |
| **IHOS** | Integrated Housing Operating System | Unified flow: Search → Match → Negotiate → Interview → Shift → Settle |

---

## 3. Data Flow

- **Search:** User → API → Cognitive Search → PostgreSQL → Ranked results (PGRM/Recommender).
- **Negotiation:** User ↔ CRNE ↔ Negotiations table.
- **Roommate Match:** Likes → PostgreSQL/SQLite → PGRM compatibility → Matches; video unlock post-match.
- **Video Call:** Match exists → WebRTC signaling via Socket.IO → Peer connection.
- **Relocation:** Order → SRI → Routes & cost → Booking → Payments.

---

## 4. Technology Mapping

| Layer | Technology |
|-------|------------|
| Frontend | HTML5, CSS3, Tailwind, JavaScript, Glassmorphism, Dark/Light mode |
| API | FastAPI, JWT, REST |
| AI | NLP (intent), RL (negotiation), Graph ML (PGRM), Recommendation models |
| Data | PostgreSQL/SQLite (primary) |
| Real-time | WebRTC, Socket.IO |
| Payments | Stripe/Payment gateway integration |

---

## 5. Security & Scalability

- JWT for auth.
- Rate limiting at API gateway.
- Horizontal scaling: stateless API; database for state.
- WebRTC TURN/STUN for NAT traversal in production.

---

*Document part of RoomiAI CHIS. © All rights reserved. Patent-pending.*
