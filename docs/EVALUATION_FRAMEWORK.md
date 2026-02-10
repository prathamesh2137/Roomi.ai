# RoomiAI CHIS – Evaluation Framework

For research paper and benchmarking.

---

## 1. Datasets

### 1.1 Properties

- **Schema:** id, title, city, area, price, bhk, type, furnishing, amenities, latitude, longitude, images.
- **Seed:** Use `backend/seed_db.py` to populate sample properties (Bangalore, Mumbai, Delhi, Hyderabad).
- **Research:** Extend with real listings (scraped or licensed) and anonymize; split train/val/test for fair rent and recommendation.

### 1.2 Roommates

- **Schema:** id, name, age, gender, city, budget_min/max, sleep_schedule, food_habit, cleanliness, work_hours, music_preference, smoking, drinking, personality, interests, profile_image.
- **Seed:** Use `backend/seed_db.py` for sample roommates.
- **Research:** Collect preference labels (e.g., “would room with” / “would not”) for Precision@K and NDCG.

---

## 2. Metrics

| Module | Metric | Description |
|--------|--------|-------------|
| **CRNE** | Deal rate | % of negotiations ending in agreement |
| **CRNE** | Avg rent reduction % | (listed − agreed) / listed × 100 |
| **CRNE** | Rounds to agreement | Mean rounds when deal is reached |
| **PGRM** | Precision@K | % of top-K that user would room with |
| **PGRM** | NDCG@K | Normalized discounted cumulative gain for ranking |
| **PGRM** | Vibe score distribution | Mean, std, histogram over pairs |
| **CHI-Bot** | Intent F1 | Macro F1 for intent classification |
| **CHI-Bot** | Task completion rate | % of dialogues that complete search/book |
| **CHI-Bot** | CSAT | User satisfaction (survey) |
| **SRI** | Cost MAE / RMSE | Error vs. actual relocation cost |
| **SRI** | Route length vs. baseline | % improvement over naive order |
| **Recommender** | Hit rate, MRR | Property/roommate recommendation quality |

---

## 3. Experimental Setup

- **CRNE:** Run N negotiations (tenant vs. simulated landlord); record deal rate, reduction %, rounds. Optionally train on historical negotiations.
- **PGRM:** For each user, get top-K recommendations; compare to held-out “would room with” labels. Report Precision@K, NDCG@K.
- **CHI-Bot:** Label a test set of utterances with intent/entities; run bot; compute intent F1 and entity accuracy. Optional: A/B task completion.
- **SRI:** Historical relocation orders: split train/test; train cost model; report MAE/RMSE. Route: compare SRI route length to baseline (e.g., arbitrary order).

---

## 4. Benchmarking

- **API latency:** Measure p50, p95 for `/cognitive-search`, `/ai-negotiation/start`, `/roommate-match/recommendations`, `/chatbot`.
- **Throughput:** Requests per second under load (e.g., locust) for key endpoints.
- **DB:** Index on (city, price) for properties; (city, user_id) for roommates and likes.

---

## 5. Reproducibility

- **Seed:** Fixed random seed in seed script if any randomness.
- **Config:** Document alpha (PGRM), discount_factor (CRNE), max_rounds (CRNE), base rates (SRI).
- **Version:** Pin backend/frontend dependencies (requirements.txt, package.json if added).
