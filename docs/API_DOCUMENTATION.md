# RoomiAI CHIS – API Documentation

**Base URL:** `http://localhost:8000` (or your deployment URL)  
**Auth:** Bearer token in `Authorization` header for protected routes.

---

## Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register user. Body: `{ email, password, full_name, phone?, is_landlord? }` |
| POST | `/auth/login` | Login. Body: `{ email, password }`. Returns `{ access_token, token_type, expires_in }` |

---

## Properties

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/properties` | List properties. Query: `city`, `min_price`, `max_price`, `bhk`, `type`, `skip`, `limit` |
| POST | `/properties` | Create property (auth). Body: PropertyCreate |
| GET | `/properties/{property_id}` | Get single property |

---

## Roommates

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/roommates` | List roommates. Query: `city`, `skip`, `limit` |
| POST | `/roommates` | Create roommate profile (auth). Body: RoommateCreate |
| GET | `/roommates/me` | Get current user's roommate profile |
| GET | `/roommates/{roommate_id}` | Get single roommate |

---

## Cognitive Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/cognitive-search` | AI-ranked search. Body: `{ query?, city?, min_price?, max_price?, bhk?, type?, search_type: "properties" \| "roommates" }` |

---

## AI Negotiation (CRNE)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai-negotiation/start` | Start negotiation. Body: `{ property_id, tenant_message? }` |
| GET | `/ai-negotiation/{negotiation_id}` | Get negotiation |
| POST | `/ai-negotiation/{negotiation_id}/respond` | Get landlord counter-offer. Body: `{ message?, offer? }` |

---

## Roommate Match (PGRM)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/roommate-match/like` | Like a user. Body: `{ liked_user_id }` |
| GET | `/roommate-match/matches` | List user's matches |
| GET | `/roommate-match/recommendations` | Top vibe-matched roommates. Query: `city?` |

---

## Video Call

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/video-call/room` | Create room. Query: `match_id` |
| GET | `/video-call/room/{room_id}` | Get room (offer/answer/ICE) |
| POST | `/video-call/room/{room_id}/offer` | Set SDP offer. Body: `{ sdp, type }` |
| POST | `/video-call/room/{room_id}/answer` | Set SDP answer. Body: `{ sdp, type }` |
| POST | `/video-call/room/{room_id}/ice` | Add ICE candidate. Body: candidate object |

---

## Relocation (SRI)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/relocation-intelligence/estimate` | Cost estimate. Body: `{ pickup_address, drop_address, pickup_lat?, pickup_lon?, drop_lat?, drop_lon? }` |
| POST | `/relocation-intelligence/order` | Create order (auth). Body: RelocationRequest |
| GET | `/relocation-intelligence/orders` | List user's orders |

---

## Chatbot (CHI-Bot)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chatbot` | Send message. Body: `{ message, session_id? }`. Returns `{ reply, intent?, entities?, recommendations? }` |

---

## Recommendation Engine

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/recommendation-engine/properties` | Recommended properties. Query: `city?`, `max_price?`, `limit?` |

---

## Payment

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/payment/create` | Create payment intent. Query: `amount`, `order_id?`, `payment_type?` |
| POST | `/payment/confirm` | Confirm payment. Query: `payment_intent_id` |

---

Interactive docs: `/api/docs` (Swagger), `/api/redoc` (ReDoc).
