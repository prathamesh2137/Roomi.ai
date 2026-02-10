# RoomiAI CHIS – Patent-Ready System Description

**Title:** Cognitive Housing Intelligence System and Methods for AI-Powered Rental Negotiation, Personality-Based Roommate Matching, and Smart Relocation

**Classification:** Software / Method patent  
**Status:** Draft for patent filing

---

## 1. Field of the Invention

The invention relates to an integrated software system and methods for housing search, rent negotiation, roommate compatibility matching, conversational assistance, and relocation planning, using cognitive AI components.

---

## 2. Background and Problems

Existing rental and roommate platforms rely on static filters, manual negotiation, and lack (a) autonomous rent negotiation, (b) personality-based roommate compatibility, (c) conversational housing assistance, and (d) integrated relocation planning. There is no single cognitive system that combines these in a unified workflow.

---

## 3. Summary of the Invention

A Cognitive Housing Intelligence System (CHIS) comprises:

- **Cognitive Rent Negotiation Engine (CRNE):** A software module that predicts fair rent from property and market features and generates counter-offers for tenant and landlord in a multi-round negotiation, optionally using reinforcement learning from historical negotiations.
- **Personality Graph Roommate Matching (PGRM):** A method that encodes lifestyle and personality attributes into vectors, computes a compatibility (vibe) score between pairs using similarity and agreement metrics, and ranks roommates for a given user (e.g., top-K by vibe score) with optional city and budget filters.
- **Conversational Housing Intelligence Bot (CHI-Bot):** A dialogue system that detects user intent and entities from natural language, maintains context, and produces structured decisions and recommendations (e.g., property search, roommate suggestions, relocation booking).
- **Smart Relocation Intelligence (SRI):** A module that estimates relocation cost from distance and load parameters and optimizes route waypoints (e.g., TSP-style) for pickup and drop.
- **Integrated Housing Operating System (IHOS):** A unified workflow that connects search, roommate match (including like/match and video call), negotiation, and relocation booking in one platform.

---

## 4. Detailed Description of Embodiments

### 4.1 CRNE

- Inputs: property attributes (location, size, furnishing, amenities), listed price, negotiation history, round number.
- Fair rent prediction: deterministic or ML-based function of attributes and optional market trend.
- Tenant policy: first offer below fair rent; subsequent offers move toward fair rent within a maximum round limit.
- Landlord policy: counter-offer between tenant offer and listed price, with optional acceptance threshold near fair rent.
- Outputs: suggested offer, natural language message, agreement flag.

### 4.2 PGRM

- Inputs: two roommate profiles (sleep, food, cleanliness, work hours, music, smoking, drinking, personality tags, interests, budget, city).
- Encoding: fixed-length vector per profile (numeric and categorical encoding, optional L2 normalization).
- Similarity: cosine similarity between vectors; lifestyle agreement as weighted sum of categorical matches.
- Vibe score: convex combination of similarity (scaled to 0–1) and lifestyle agreement, scaled to 0–100.
- Output: vibe score; optional ranked list of roommates for a given user (top-K).

### 4.3 CHI-Bot

- Input: current user message and optional conversation context.
- Intent detection: classification into search_property, search_roommate, negotiate_rent, get_recommendation, relocation_help, faq, greeting, goodbye, unknown.
- Entity extraction: city, budget range, BHK, etc., from message or context.
- Response generation: template or NLG from intent and entities; optional call to recommendation or CRNE/SRI.
- Output: reply text, intent, entities, optional list of recommendations.

### 4.4 SRI

- Cost estimation: function of distance (e.g., haversine or road), volume/weight, floor penalties; optional regression model on historical orders.
- Route optimization: waypoints (pickup and drop); ordering by TSP heuristic (e.g., nearest neighbour) to minimize distance or time.
- Output: estimated cost, ordered waypoints, optional duration.

### 4.5 IHOS

- User flow: register/login → search (properties or roommates) → filter → like (roommate) → match (mutual like) → video call (post-match) → negotiate (property) → book relocation.
- Data: users, properties, roommates, likes, matches, negotiations, relocation orders, chat logs, payments.
- APIs: auth, properties, roommates, cognitive-search, ai-negotiation, roommate-match, video-call, relocation-intelligence, chatbot, recommendation-engine, payment.

---

## 5. Claims (Draft)

1. A cognitive housing intelligence system comprising: a cognitive rent negotiation engine that predicts fair rent and generates counter-offers; a personality graph roommate matching module that computes compatibility scores between roommate profiles; a conversational housing intelligence bot that detects intent and entities and returns recommendations; and a smart relocation intelligence module that estimates cost and optimizes route.
2. The system of claim 1, wherein the cognitive rent negotiation engine uses a fair rent prediction and tenant and landlord policies to conduct multi-round negotiation.
3. The system of claim 1, wherein the personality graph roommate matching module encodes profiles into vectors and computes a vibe score as a function of cosine similarity and lifestyle agreement.
4. The system of claim 1, wherein the conversational housing intelligence bot classifies user intent and extracts entities to trigger property or roommate recommendations or relocation booking.
5. The system of claim 1, wherein the smart relocation intelligence module estimates cost from distance and load and orders waypoints using a TSP-style heuristic.
6. An integrated housing operating system providing a unified workflow of search, roommate match, video call, negotiation, and relocation booking.
7. Methods corresponding to the above system components (negotiation, matching, dialogue, relocation, unified flow).

---

## 6. Novelty and Distinctiveness

- **CRNE:** Autonomous, policy-based negotiation with fair rent baseline (distinct from manual or rule-only systems).
- **PGRM:** Personality/lifestyle embedding and vibe score (0–100) with graph-style compatibility (distinct from simple filters).
- **CHI-Bot:** Housing-specific intent/entity pipeline and integration with CRNE/PGRM/SRI (distinct from generic chatbots).
- **SRI:** Integrated cost and route optimization within a housing platform (distinct from standalone logistics).
- **IHOS:** Single platform flow from search to settle (distinct from fragmented tools).

---

*This document is for patent drafting support. Consult a patent attorney for formal filing.*
