# RoomiAI CHIS – Research Paper Outline

**Target:** IEEE / Springer / Scopus  
**Title (suggested):** *Cognitive Housing Intelligence System: AI-Powered Rental Negotiation, Personality-Based Roommate Matching, and Smart Relocation*

---

## 1. Abstract

- Problem: Limitations of existing rental platforms (static filters, no negotiation AI, no personality matching, no integrated relocation).
- Solution: CHIS integrating CRNE, PGRM, CHI-Bot, SRI, and IHOS.
- Key results: Design and implementation of negotiation engine, vibe score (0–100), conversational assistant, relocation cost/route optimization.
- Keywords: Cognitive housing, rent negotiation, roommate matching, personality graph, conversational AI, smart relocation.

---

## 2. Introduction

- Motivation: Gap in intelligent, end-to-end housing platforms.
- Objectives: (1) Autonomous rent negotiation, (2) psychological roommate matching, (3) conversational decision support, (4) integrated relocation.
- Contributions: Novel CRNE, PGRM algorithm, CHI-Bot pipeline, SRI module, unified IHOS flow.
- Paper structure.

---

## 3. Related Work

- Rental platforms (NoBroker, MagicBricks, Housing, 99acres): features and limitations.
- Negotiation agents: RL and dialogue-based systems.
- Recommender systems: collaborative filtering, content-based, graph-based.
- Chatbots and NLP for housing.
- Relocation and logistics optimization.

---

## 4. System Architecture

- High-level CHIS architecture (Client → API Gateway → Cognitive AI Layer → Decision Engine → Execution Services).
- Component diagram: CRNE, PGRM, CHI-Bot, SRI, Recommendation Engine.
- Data flow: search, negotiation, match, video, relocation.
- Technology stack: FastAPI, PostgreSQL/SQLite, WebRTC.

---

## 5. Methodology

### 5.1 Cognitive Rent Negotiation Engine (CRNE)

- MDP formulation (state, action, reward).
- Fair rent prediction model (features, baseline).
- Tenant and landlord policy (counter-offer generation).
- Learning from past negotiations (replay, update).

### 5.2 Personality Graph Roommate Matching (PGRM)

- Lifestyle and personality encoding (embedding vector).
- Vibe score: cosine similarity + lifestyle agreement; scaling 0–100.
- Top-K selection with city and budget filters.
- Evaluation: Precision@K, NDCG.

### 5.3 Conversational Housing Intelligence Bot (CHI-Bot)

- Intent detection (keyword/regex or classifier).
- Entity extraction (city, budget, BHK).
- Context-aware dialogue and slot filling.
- Integration with recommendation engine.

### 5.4 Smart Relocation Intelligence (SRI)

- Cost prediction (distance, volume, floor).
- Route optimization (TSP-style, waypoints).
- Scheduling (optional).

### 5.5 Integrated Housing Operating System (IHOS)

- Unified flow: Search → Match → Negotiate → Interview (video) → Shift → Settle.

---

## 6. Implementation

- Backend: FastAPI, PostgreSQL/SQLite schema.
- Frontend: Tailwind, glassmorphism UI, dashboard and modules.
- AI engines: CRNE, PGRM, CHI-Bot, SRI (libraries and pseudocode).
- Video: WebRTC signaling (offer/answer/ICE).
- Security: JWT, CORS.

---

## 7. Evaluation

- Datasets: properties and roommates (schema, sample size).
- Metrics: CRNE (deal rate, rent reduction %, rounds); PGRM (Precision@K, NDCG); CHI-Bot (intent F1, task completion); SRI (cost MAE, route length).
- Experimental setup: train/test split, baselines.
- Results and discussion: tables, figures, ablation.

---

## 8. Discussion

- Limitations: MVP scope, single-city factors, signaling scalability.
- Future work: full RL training, transformer-based chatbot, multi-city market model.
- Ethical and privacy considerations.

---

## 9. Conclusion

- Summary of CHIS and contributions.
- Impact for research and practice.

---

## 10. References

- IEEE/Springer style; include prior work on negotiation, recommendation, chatbots, logistics.

---

## 11. Appendices (optional)

- API endpoints summary.
- Database schema (ER or table list).
- Sample screenshots (dashboard, negotiation, match, chatbot).
