# RoomiAI CHIS: Algorithm Designs

**Purpose:** Research paper pseudocode, mathematical models, and evaluation metrics.

---

## 1. Cognitive Rent Negotiation Engine (CRNE)

### 1.1 Problem Formulation (MDP)

- **State** \( s_t \): (listed_price, area, bhk, city, historical_rents, negotiation_history, round)
- **Action** \( a_t \): (offer_value, message_type: propose | accept | decline | counter)
- **Reward** \( R \): rent_saved for tenant; deal_closed for landlord; penalize excessive rounds.
- **Transition**: Deterministic given counter-offer acceptance.

### 1.2 Fair Rent Prediction (Baseline for CRNE)

```
FUNCTION FairRentPredict(property):
  features ← [area, bhk, city_encoding, furnishing, amenities_vector]
  base_price ← MLP(features)  // trained on historical listings
  market_adj ← GetMarketTrend(city, current_month)
  RETURN base_price * (1 + market_adj)
```

### 1.3 Negotiation Agent (Policy)

```
FUNCTION CRNE_NextAction(state, role):
  fair_rent ← FairRentPredict(state.property)
  IF role = "tenant":
    optimal_offer ← fair_rent * (1 - discount_factor)
    action ← SampleFromPolicy(state, optimal_offer)  // ε-greedy or softmax
  ELSE:
    action ← LandlordResponseModel(state, fair_rent)
  RETURN action
```

### 1.4 Learning from Past Negotiations

- Store (state, action, reward, next_state) in replay buffer.
- Update Q-network or policy gradient on batch.
- Evaluation metric: Deal rate, average rent reduction %, rounds to agreement.

---

## 2. Personality Graph Roommate Matching (PGRM)

### 2.1 Personality Embedding

- **Input:** lifestyle features (sleep_schedule, cleanliness, work_hours, music_preference, smoking, drinking, personality_traits, interests).
- **Encoding:** Categorical → one-hot or learned embedding; numerics normalized.
- **Output:** Vector \( \mathbf{p} \in \mathbb{R}^d \) (e.g. d=32).

```
FUNCTION EncodeVibeProfile(profile):
  vec ← []
  FOR each feature IN profile:
    vec.append(Embed(feature))   // learned or one-hot
  RETURN Normalize(Concatenate(vec))
```

### 2.2 Compatibility (Vibe) Score

- \( \text{vibe}(u, v) = \alpha \cdot \cos(\mathbf{p}_u, \mathbf{p}_v) + (1-\alpha) \cdot \text{lifestyle\_agreement}(u,v) \)
- lifestyle_agreement: weighted sum of binary/categorical agreements (same city, budget range, etc.).
- Score scaled to 0–100.

```
FUNCTION VibeScore(profile_a, profile_b):
  emb_a ← EncodeVibeProfile(profile_a)
  emb_b ← EncodeVibeProfile(profile_b)
  sim ← CosineSimilarity(emb_a, emb_b)
  lifestyle ← LifestyleAgreement(profile_a, profile_b)
  RETURN 100 * (alpha * (sim+1)/2 + (1-alpha) * lifestyle)
```

### 2.3 K-NN Best Roommate Suggestions

- For user \( u \), compute vibe score with all eligible roommates (same city, budget overlap).
- Select top-K by vibe score; optionally filter by mutual preferences.
- Evaluation: Precision@K, NDCG, user satisfaction (A/B or surveys).

---

## 3. Conversational Housing Intelligence Bot (CHI-Bot)

### 3.1 Intent Detection

- Intents: search_property, search_roommate, negotiate_rent, get_recommendation, relocation_help, faq, greeting, goodbye.
- Model: Multi-class classifier (e.g. small transformer or BERT-base) on last N turns + current message.

```
FUNCTION DetectIntent(message, context):
  input ← Concatenate(context.last_turns, message)
  logits ← NLPModel(input)
  intent ← ArgMax(logits)
  confidence ← SoftMax(logits)[intent]
  RETURN intent, confidence
```

### 3.2 Context-Aware Dialogue

- Maintain: current_intent, entities (city, budget, bhk), conversation_state.
- Slot filling for search; then call Recommendation Engine or CRNE/SRI.
- Convert bot response + structured result (e.g. list of properties) to natural language template or NLG.

### 3.3 Evaluation

- Intent accuracy, F1; task completion rate; user satisfaction (CSAT).

---

## 4. Smart Relocation Intelligence (SRI)

### 4.1 Cost Prediction

- Input: distance, volume/weight, floor (elevator/stairs), date.
- Model: Regression (e.g. gradient boosting) on historical relocation_orders.
- Output: predicted cost and confidence interval.

### 4.2 Route Optimization

- Input: pickup points, drop point, time windows.
- Output: ordered sequence to minimize distance/time; optionally multi-truck.
- Method: TSP heuristic or OR-Tools/Google VRP style (for research, simplified TSP is sufficient).

```
FUNCTION OptimizeRoute(pickup_locations, drop_location):
  waypoints ← pickup_locations + [drop_location]
  route ← TSP_Heuristic(waypoints)   // e.g. nearest neighbour
  RETURN route, EstimatedDistance(route)
```

### 4.3 Evaluation

- MAE/RMSE for cost prediction; route length vs. baseline; on-time % for scheduling.

---

## 5. Recommendation Engine (Unified)

- **Property:** Collaborative filtering (user–property interactions) + content-based (features). Hybrid score = \( \beta \cdot \text{CF} + (1-\beta) \cdot \text{CB} \).
- **Roommate:** PGRM vibe score as primary; secondary: same city, budget filter.
- Metrics: Hit rate, MRR, diversity.

---

## 6. Evaluation Framework Summary

| Module | Metrics |
|--------|---------|
| CRNE | Deal rate, avg rent reduction %, rounds to deal |
| PGRM | Precision@K, NDCG, vibe score distribution |
| CHI-Bot | Intent F1, task completion, CSAT |
| SRI | Cost MAE/RMSE, route efficiency, on-time % |
| Recommender | Hit rate, MRR, diversity |

---

*RoomiAI CHIS Algorithm Design. © All rights reserved. Patent-pending.*
