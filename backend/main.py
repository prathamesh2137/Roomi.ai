"""
RoomiAI CHIS - FastAPI Application
Cognitive Housing Intelligence System - API Gateway
© All rights reserved. Patent-pending.
"""

import os
import uuid
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse
from sqlalchemy.orm import Session
import json
from typing import Dict, Set

from database import get_db, init_db
from models import (
    User, Property, PropertyImage, Roommate, VibeProfile, Like, Match,
    Negotiation, ChatLog, RelocationOrder, RelocationRoute, Payment, VideoCall,
    Message, CompatibilityAnswer, PostedRoom, Connection,
)
from schemas import (
    UserCreate, UserLogin, Token, UserResponse,
    PropertyCreate, PropertyUpdate, PropertyResponse,
    RoommateCreate, RoommateUpdate, RoommateResponse, RoommateWithVibe,
    NegotiationCreate, NegotiationMessage, NegotiationResponse,
    LikeRequest, MatchResponse,
    ChatMessage, ChatResponse,
    RelocationRequest, RelocationResponse,
    CognitiveSearchRequest,
    CompatibilityAnswerSubmit,
    ConnectRequest, MessageResponse, ReplyRequest,
    PostedRoomCreate, PostedRoomResponse, SendMessageToOwnerRequest, VibeWithResponse,
)
from auth import get_password_hash, create_access_token, get_current_user
from ai_engine.negotiation_ai import CognitiveRentNegotiationEngine
from ai_engine.vibe_matcher import PersonalityGraphRoommateMatcher
from ai_engine.recommender import RecommendationEngine
from ai_engine.chatbot import ConversationalHousingIntelligenceBot
from relocation import SmartRelocationIntelligence
from payment import create_payment_intent, confirm_payment
from video_call import create_room, get_room, set_offer, set_answer, add_ice_candidate

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        # connection_id -> Set[WebSocket]
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # WebSocket -> (user_id, connection_id)
        self.websocket_to_user: Dict[WebSocket, tuple] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str, connection_id: str):
        await websocket.accept()
        if connection_id not in self.active_connections:
            self.active_connections[connection_id] = set()
        self.active_connections[connection_id].add(websocket)
        self.websocket_to_user[websocket] = (user_id, connection_id)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.websocket_to_user:
            user_id, connection_id = self.websocket_to_user[websocket]
            if connection_id in self.active_connections:
                self.active_connections[connection_id].discard(websocket)
                if not self.active_connections[connection_id]:
                    del self.active_connections[connection_id]
            del self.websocket_to_user[websocket]
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)
    
    async def broadcast_to_connection(self, message: dict, connection_id: str, exclude_websocket: WebSocket = None):
        if connection_id in self.active_connections:
            for connection in self.active_connections[connection_id]:
                if connection != exclude_websocket:
                    try:
                        await connection.send_json(message)
                    except:
                        pass

manager = ConnectionManager()

app = FastAPI(
    title="RoomiAI CHIS API",
    description="Cognitive Housing Intelligence System - Rental, Roommate Matching, Negotiation, Relocation",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# AI engines (singleton)
crne = CognitiveRentNegotiationEngine()
pgrm = PersonalityGraphRoommateMatcher()
recommender = RecommendationEngine(vibe_matcher=pgrm)
chi_bot = ConversationalHousingIntelligenceBot()
sri = SmartRelocationIntelligence()


@app.on_event("startup")
def startup():
    init_db()


# ---------- Auth ----------
@app.post("/auth/register", response_model=UserResponse)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        full_name=data.full_name,
        phone=data.phone,
        is_landlord=data.is_landlord,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    from auth import verify_password
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    access_token = create_access_token(data={"sub": user.id})
    return Token(access_token=access_token, token_type="bearer", expires_in=60 * 24)


@app.get("/auth/me", response_model=UserResponse)
def get_current_user_profile(user: User = Depends(get_current_user)):
    """Return current logged-in user (so frontend can show Edit/Delete only for own properties)."""
    return user


@app.get("/auth/profile-complete")
def profile_complete(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Check if user has completed roommate profile (required before accessing rooms)."""
    r = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    return {"profile_complete": r is not None and (r.name or r.city)}


# ---------- Properties ----------
@app.get("/properties", response_model=List[PropertyResponse])
def list_properties(
    city: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    bhk: Optional[int] = None,
    type: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    q = db.query(Property).filter(Property.is_available == True)
    if city:
        q = q.filter(Property.city.ilike(f"%{city}%"))
    if min_price is not None:
        q = q.filter(Property.price >= min_price)
    if max_price is not None:
        q = q.filter(Property.price <= max_price)
    if bhk is not None:
        q = q.filter(Property.bhk >= bhk)
    if type:
        q = q.filter(Property.type.ilike(type))
    items = q.offset(skip).limit(min(limit, 500)).all()
    return items


@app.post("/properties", response_model=PropertyResponse)
def create_property(
    data: PropertyCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prop = Property(
        owner_id=user.id,
        title=data.title,
        city=data.city,
        area=data.area,
        price=data.price,
        bhk=data.bhk,
        type=data.type,
        furnishing=data.furnishing,
        amenities=data.amenities,
        latitude=data.latitude,
        longitude=data.longitude,
        description=data.description,
    )
    db.add(prop)
    db.commit()
    db.refresh(prop)
    return prop


@app.get("/properties/{property_id}", response_model=PropertyResponse)
def get_property(property_id: str, db: Session = Depends(get_db)):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    return prop


@app.put("/properties/{property_id}", response_model=PropertyResponse)
def update_property(
    property_id: str,
    data: PropertyUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    if prop.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this property")
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(prop, field, value)
    db.commit()
    db.refresh(prop)
    return prop


@app.delete("/properties/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_property(
    property_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    if prop.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this property")
    db.delete(prop)
    db.commit()
    return None


# ---------- Roommates ----------
@app.get("/roommates", response_model=List[RoommateResponse])
def list_roommates(
    city: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    q = db.query(Roommate).filter(Roommate.is_active == True)
    if city:
        q = q.filter(Roommate.city.ilike(f"%{city}%"))
    items = q.offset(skip).limit(limit).all()
    return items


@app.post("/roommates", response_model=RoommateResponse)
def create_roommate(
    data: RoommateCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if db.query(Roommate).filter(Roommate.user_id == user.id).first():
        raise HTTPException(status_code=400, detail="Roommate profile already exists")
    r = Roommate(
        user_id=user.id,
        name=data.name,
        age=data.age,
        gender=data.gender,
        city=data.city,
        has_room=data.has_room,
        room_address=getattr(data, "room_address", None),
        room_rent=getattr(data, "room_rent", None),
        room_type=getattr(data, "room_type", None),
        room_amenities=getattr(data, "room_amenities", None) or [],
        room_description=getattr(data, "room_description", None),
        budget_min=data.budget_min,
        budget_max=data.budget_max,
        sleep_schedule=data.sleep_schedule,
        food_habit=data.food_habit,
        cleanliness=data.cleanliness,
        work_hours=data.work_hours,
        music_preference=data.music_preference,
        smoking=data.smoking,
        drinking=data.drinking,
        personality=data.personality,
        interests=data.interests,
        profile_image=data.profile_image,
        bio=data.bio,
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


@app.get("/roommates/me", response_model=RoommateResponse)
def get_my_roommate(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    r = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Roommate profile not found")
    return r


@app.put("/roommates/me", response_model=RoommateResponse)
def update_my_roommate(
    data: RoommateUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    r = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Roommate profile not found")
    update_data = data.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(r, k, v)
    db.commit()
    db.refresh(r)
    return r


@app.get("/roommates/{roommate_id}", response_model=RoommateResponse)
def get_roommate(roommate_id: str, db: Session = Depends(get_db)):
    r = db.query(Roommate).filter(Roommate.id == roommate_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Roommate not found")
    return r


# ---------- Cognitive Search ----------
@app.post("/cognitive-search")
def cognitive_search(
    body: CognitiveSearchRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if body.search_type == "properties":
        q = db.query(Property).filter(Property.is_available == True)
        if body.city:
            q = q.filter(Property.city.ilike(f"%{body.city}%"))
        if body.min_price is not None:
            q = q.filter(Property.price >= body.min_price)
        if body.max_price is not None:
            q = q.filter(Property.price <= body.max_price)
        if body.bhk is not None:
            q = q.filter(Property.bhk >= body.bhk)
        if body.type:
            q = q.filter(Property.type.ilike(body.type))
        items = q.limit(50).all()
        props = [
            {
                "id": p.id,
                "title": p.title,
                "city": p.city,
                "area": p.area,
                "price": p.price,
                "bhk": p.bhk,
                "type": p.type,
                "furnishing": p.furnishing,
                "amenities": p.amenities or [],
            }
            for p in items
        ]
        ranked = recommender.recommend_properties(
            user_preferences={},
            candidates=props,
            city=body.city,
            max_price=body.max_price,
            min_price=body.min_price,
            bhk=body.bhk,
            property_type=body.type,
            top_k=20,
        )
        return {"results": ranked, "type": "properties"}
    else:
        q = db.query(Roommate).filter(Roommate.is_active == True)
        if body.city:
            q = q.filter(Roommate.city.ilike(f"%{body.city}%"))
        items = q.limit(100).all()
        my_profile = db.query(Roommate).filter(Roommate.user_id == user.id).first()
        if not my_profile:
            return {"results": [{"id": r.id, "name": r.name, "city": r.city, "vibe_score": None} for r in items], "type": "roommates"}
        my_dict = {
            "sleep_schedule": my_profile.sleep_schedule,
            "food_habit": my_profile.food_habit,
            "cleanliness": my_profile.cleanliness,
            "work_hours": my_profile.work_hours,
            "music_preference": my_profile.music_preference,
            "smoking": my_profile.smoking,
            "drinking": my_profile.drinking,
            "personality": my_profile.personality or [],
            "interests": my_profile.interests or [],
            "budget_min": my_profile.budget_min,
            "budget_max": my_profile.budget_max,
            "city": my_profile.city,
        }
        candidates = [
            {
                "id": r.id,
                "user_id": r.user_id,
                "name": r.name,
                "city": r.city,
                "sleep_schedule": r.sleep_schedule,
                "food_habit": r.food_habit,
                "cleanliness": r.cleanliness,
                "work_hours": r.work_hours,
                "music_preference": r.music_preference,
                "smoking": r.smoking,
                "drinking": r.drinking,
                "personality": r.personality or [],
                "interests": r.interests or [],
                "budget_min": r.budget_min,
                "budget_max": r.budget_max,
            }
            for r in items if r.user_id != user.id
        ]
        ranked = recommender.recommend_roommates(my_dict, candidates, city=body.city, top_k=20)
        return {"results": ranked, "type": "roommates"}


# ---------- AI Negotiation (CRNE) ----------
@app.post("/ai-negotiation/start", response_model=NegotiationResponse)
def start_negotiation(
    data: NegotiationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prop = db.query(Property).filter(Property.id == data.property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    existing = db.query(Negotiation).filter(
        Negotiation.property_id == prop.id,
        Negotiation.tenant_id == user.id,
        Negotiation.status == "ongoing",
    ).first()
    if existing:
        return existing
    turn = crne.process_negotiation_turn(
        "tenant",
        prop.price,
        None,
        [],
        {"city": prop.city, "bhk": prop.bhk, "furnishing": prop.furnishing, "amenities": prop.amenities},
    )
    neg = Negotiation(
        property_id=prop.id,
        tenant_id=user.id,
        listed_price=prop.price,
        current_offer=turn["offer"],
        status="ongoing",
        rounds=1,
        history=[{"role": "tenant", "message": turn["message"], "offer": turn["offer"], "timestamp": datetime.utcnow().isoformat()}],
    )
    db.add(neg)
    db.commit()
    db.refresh(neg)
    return neg


@app.get("/ai-negotiation/{negotiation_id}", response_model=NegotiationResponse)
def get_negotiation(negotiation_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    neg = db.query(Negotiation).filter(Negotiation.id == negotiation_id).first()
    if not neg or neg.tenant_id != user.id:
        raise HTTPException(status_code=404, detail="Negotiation not found")
    return neg


@app.post("/ai-negotiation/{negotiation_id}/respond", response_model=NegotiationResponse)
def respond_negotiation(
    negotiation_id: str,
    body: NegotiationMessage,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    neg = db.query(Negotiation).filter(Negotiation.id == negotiation_id).first()
    if not neg or neg.tenant_id != user.id or neg.status != "ongoing":
        raise HTTPException(status_code=404, detail="Negotiation not found")
    prop = db.query(Property).filter(Property.id == neg.property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    ctx = {"city": prop.city, "bhk": prop.bhk, "furnishing": prop.furnishing, "amenities": prop.amenities}
    # Landlord (AI) counter
    turn = crne.process_negotiation_turn(
        "landlord",
        neg.listed_price,
        neg.current_offer,
        neg.history or [],
        ctx,
    )
    neg.history = (neg.history or []) + [
        {"role": "landlord", "message": turn["message"], "offer": turn["offer"], "timestamp": datetime.utcnow().isoformat()},
    ]
    neg.current_offer = turn["offer"]
    neg.rounds = (neg.rounds or 0) + 1
    if abs(turn["offer"] - turn["fair_rent"]) < 100:
        neg.status = "agreed"
        neg.agreed_price = turn["offer"]
    db.commit()
    db.refresh(neg)
    return neg


# ---------- Roommate Match (Like & Match) ----------
@app.post("/roommate-match/like")
def like_roommate(
    data: LikeRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if data.liked_user_id == user.id:
        raise HTTPException(status_code=400, detail="Cannot like yourself")
    existing = db.query(Like).filter(Like.liker_id == user.id, Like.liked_id == data.liked_user_id).first()
    if existing:
        return {"message": "Already liked", "match": False}
    like = Like(liker_id=user.id, liked_id=data.liked_user_id)
    db.add(like)
    db.commit()
    # Check mutual like
    mutual = db.query(Like).filter(
        Like.liker_id == data.liked_user_id,
        Like.liked_id == user.id,
    ).first()
    if mutual:
        u1, u2 = min(user.id, data.liked_user_id), max(user.id, data.liked_user_id)
        if not db.query(Match).filter(Match.user1_id == u1, Match.user2_id == u2).first():
            r1 = db.query(Roommate).filter(Roommate.user_id == user.id).first()
            r2 = db.query(Roommate).filter(Roommate.user_id == data.liked_user_id).first()
            vibe = 0.0
            if r1 and r2:
                vibe = pgrm.vibe_score(
                    {"sleep_schedule": r1.sleep_schedule, "food_habit": r1.food_habit, "cleanliness": r1.cleanliness, "work_hours": r1.work_hours, "music_preference": r1.music_preference, "smoking": r1.smoking, "drinking": r1.drinking, "personality": r1.personality or [], "interests": r1.interests or [], "budget_min": r1.budget_min, "budget_max": r1.budget_max, "city": r1.city},
                    {"sleep_schedule": r2.sleep_schedule, "food_habit": r2.food_habit, "cleanliness": r2.cleanliness, "work_hours": r2.work_hours, "music_preference": r2.music_preference, "smoking": r2.smoking, "drinking": r2.drinking, "personality": r2.personality or [], "interests": r2.interests or [], "budget_min": r2.budget_min, "budget_max": r2.budget_max, "city": r2.city},
                )
            match = Match(user1_id=u1, user2_id=u2, vibe_score=vibe)
            db.add(match)
            db.commit()
        return {"message": "It's a match!", "match": True}
    return {"message": "Like sent", "match": False}


@app.get("/roommate-match/matches")
def list_matches(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    m1 = db.query(Match).filter(Match.user1_id == user.id).all()
    m2 = db.query(Match).filter(Match.user2_id == user.id).all()
    out = []
    for m in m1 + m2:
        other_id = m.user2_id if m.user1_id == user.id else m.user1_id
        other_r = db.query(Roommate).filter(Roommate.user_id == other_id).first()
        out.append({
            "id": m.id, "user1_id": m.user1_id, "user2_id": m.user2_id,
            "vibe_score": m.vibe_score, "created_at": m.created_at,
            "other_user_id": other_id, "other_roommate_id": other_r.id if other_r else None,
        })
    return out


@app.get("/roommate-match/recommendations", response_model=List[RoommateWithVibe])
def roommate_recommendations(
    city: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    my_r = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    if not my_r:
        raise HTTPException(status_code=400, detail="Create roommate profile first")
    # Complementary match: if I have a room, show people who need a room; if I need a room, show people who have a room. No city filter so we list all.
    q = db.query(Roommate).filter(
        Roommate.is_active == True,
        Roommate.user_id != user.id,
        Roommate.has_room != my_r.has_room,
    )
    if city:
        q = q.filter(Roommate.city.ilike(f"%{city}%"))
    items = q.limit(500).all()
    my_dict = {k: getattr(my_r, k) for k in ["sleep_schedule", "food_habit", "cleanliness", "work_hours", "music_preference", "smoking", "drinking", "personality", "interests", "budget_min", "budget_max", "city"]}
    my_dict["personality"] = my_dict.get("personality") or []
    my_dict["interests"] = my_dict.get("interests") or []
    candidates = [
        {
            "id": r.id,
            "user_id": r.user_id,
            "name": r.name,
            "city": r.city,
            "has_room": getattr(r, "has_room", False),
            "sleep_schedule": r.sleep_schedule,
            "food_habit": r.food_habit,
            "cleanliness": r.cleanliness,
            "work_hours": r.work_hours,
            "music_preference": r.music_preference,
            "smoking": r.smoking,
            "drinking": r.drinking,
            "personality": r.personality or [],
            "interests": r.interests or [],
            "budget_min": r.budget_min,
            "budget_max": r.budget_max,
            "age": r.age,
            "gender": r.gender,
            "bio": r.bio,
            "profile_image": r.profile_image,
        }
        for r in items
    ]
    ranked = pgrm.top_k_roommates(my_dict, candidates, k=500, city_filter=city)
    out = []
    for r in ranked:
        roommate = db.query(Roommate).filter(Roommate.id == r["id"]).first()
        if roommate:
            out.append(RoommateWithVibe(
                id=roommate.id,
                user_id=roommate.user_id,
                name=roommate.name,
                age=roommate.age,
                city=roommate.city,
                has_room=getattr(roommate, "has_room", False),
                room_address=getattr(roommate, "room_address", None),
                room_rent=getattr(roommate, "room_rent", None),
                room_type=getattr(roommate, "room_type", None),
                room_amenities=getattr(roommate, "room_amenities", None) or [],
                room_description=getattr(roommate, "room_description", None),
                budget_min=roommate.budget_min,
                budget_max=roommate.budget_max,
                sleep_schedule=roommate.sleep_schedule,
                food_habit=roommate.food_habit,
                cleanliness=roommate.cleanliness,
                work_hours=roommate.work_hours,
                music_preference=roommate.music_preference,
                smoking=roommate.smoking,
                drinking=roommate.drinking,
                personality=roommate.personality or [],
                interests=roommate.interests or [],
                profile_image=roommate.profile_image,
                bio=roommate.bio,
                created_at=roommate.created_at,
                vibe_score=r.get("vibe_score"),
            ))
    return out


@app.get("/roommate-match/rooms", response_model=List[RoommateWithVibe])
def list_rooms(
    city: Optional[str] = None,
    max_rent: Optional[float] = None,
    room_type: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List rooms posted by users who need a roommate (has_room=True). Shown in 'Find a room' to users who need a room. Excludes current user's listing."""
    q = db.query(Roommate).filter(
        Roommate.is_active == True,
        Roommate.has_room == True,
        Roommate.user_id != user.id,
    )
    if city:
        q = q.filter(Roommate.city.ilike(f"%{city}%"))
    if max_rent is not None:
        q = q.filter(Roommate.room_rent <= max_rent)
    if room_type:
        q = q.filter(Roommate.room_type == room_type)
    items = q.limit(100).all()
    my_r = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    if not my_r or not items:
        return [
            RoommateWithVibe(
                id=r.id,
                user_id=r.user_id,
                name=r.name,
                age=r.age,
                city=r.city,
                has_room=True,
                room_address=getattr(r, "room_address", None),
                room_rent=getattr(r, "room_rent", None),
                room_type=getattr(r, "room_type", None),
                room_amenities=getattr(r, "room_amenities", None) or [],
                room_description=getattr(r, "room_description", None),
                budget_min=r.budget_min,
                budget_max=r.budget_max,
                sleep_schedule=r.sleep_schedule,
                food_habit=r.food_habit,
                cleanliness=r.cleanliness,
                work_hours=r.work_hours,
                music_preference=r.music_preference,
                smoking=r.smoking,
                drinking=r.drinking,
                personality=r.personality or [],
                interests=r.interests or [],
                profile_image=r.profile_image,
                bio=r.bio,
                created_at=r.created_at,
                vibe_score=None,
            )
            for r in items
        ]
    my_dict = {k: getattr(my_r, k) for k in ["sleep_schedule", "food_habit", "cleanliness", "work_hours", "music_preference", "smoking", "drinking", "personality", "interests", "budget_min", "budget_max", "city"]}
    my_dict["personality"] = my_dict.get("personality") or []
    my_dict["interests"] = my_dict.get("interests") or []
    candidates = [
        {
            "id": r.id,
            "user_id": r.user_id,
            "name": r.name,
            "city": r.city,
            "has_room": True,
            "room_rent": getattr(r, "room_rent", None),
            "room_type": getattr(r, "room_type", None),
            "sleep_schedule": r.sleep_schedule,
            "food_habit": r.food_habit,
            "cleanliness": r.cleanliness,
            "work_hours": r.work_hours,
            "music_preference": r.music_preference,
            "smoking": r.smoking,
            "drinking": r.drinking,
            "personality": r.personality or [],
            "interests": r.interests or [],
            "budget_min": r.budget_min,
            "budget_max": r.budget_max,
            "age": r.age,
            "gender": r.gender,
            "bio": r.bio,
            "profile_image": r.profile_image,
        }
        for r in items
    ]
    ranked = pgrm.top_k_roommates(my_dict, candidates, k=50, city_filter=city)
    out = []
    for r in ranked:
        roommate = db.query(Roommate).filter(Roommate.id == r["id"]).first()
        if roommate:
            out.append(RoommateWithVibe(
                id=roommate.id,
                user_id=roommate.user_id,
                name=roommate.name,
                age=roommate.age,
                city=roommate.city,
                has_room=True,
                room_address=getattr(roommate, "room_address", None),
                room_rent=getattr(roommate, "room_rent", None),
                room_type=getattr(roommate, "room_type", None),
                room_amenities=getattr(roommate, "room_amenities", None) or [],
                room_description=getattr(roommate, "room_description", None),
                budget_min=roommate.budget_min,
                budget_max=roommate.budget_max,
                sleep_schedule=roommate.sleep_schedule,
                food_habit=roommate.food_habit,
                cleanliness=roommate.cleanliness,
                work_hours=roommate.work_hours,
                music_preference=roommate.music_preference,
                smoking=roommate.smoking,
                drinking=roommate.drinking,
                personality=roommate.personality or [],
                interests=roommate.interests or [],
                profile_image=roommate.profile_image,
                bio=roommate.bio,
                created_at=roommate.created_at,
                vibe_score=r.get("vibe_score"),
            ))
    return out


# ---------- Posted rooms (multiple rooms per user: post room / find room) ----------
@app.post("/roommate-match/posted-rooms", response_model=PostedRoomResponse)
def create_posted_room(
    body: PostedRoomCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """User who wants a roommate can post a room. One user can post multiple rooms."""
    room = PostedRoom(
        owner_id=user.id,
        title=body.title,
        address=body.address,
        city=body.city,
        rent=body.rent,
        room_type=body.room_type,
        amenities=body.amenities or [],
        description=body.description,
    )
    db.add(room)
    db.commit()
    db.refresh(room)
    owner_roommate = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    return PostedRoomResponse(
        id=room.id, owner_id=room.owner_id, owner_name=user.full_name,
        owner_roommate_id=owner_roommate.id if owner_roommate else None,
        title=room.title, address=room.address, city=room.city, rent=room.rent,
        room_type=room.room_type, amenities=room.amenities or [], description=room.description,
        created_at=room.created_at,
    )


@app.get("/roommate-match/posted-rooms/my", response_model=List[PostedRoomResponse])
def list_my_posted_rooms(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """List rooms posted by current user (for Post a room section)."""
    rooms = db.query(PostedRoom).filter(PostedRoom.owner_id == user.id).order_by(PostedRoom.created_at.desc()).all()
    owner_roommate = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    return [
        PostedRoomResponse(
            id=r.id, owner_id=r.owner_id, owner_name=user.full_name,
            owner_roommate_id=owner_roommate.id if owner_roommate else None,
            title=r.title, address=r.address, city=r.city, rent=r.rent,
            room_type=r.room_type, amenities=r.amenities or [], description=r.description,
            created_at=r.created_at,
        )
        for r in rooms
    ]


@app.get("/roommate-match/posted-rooms", response_model=List[PostedRoomResponse])
def list_posted_rooms_for_find(
    city: Optional[str] = None,
    max_rent: Optional[float] = None,
    room_type: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List rooms posted by others (for Find a room). Excludes current user's rooms."""
    q = db.query(PostedRoom).filter(PostedRoom.owner_id != user.id)
    if city:
        q = q.filter(PostedRoom.city.ilike(f"%{city}%"))
    if max_rent is not None:
        q = q.filter(PostedRoom.rent <= max_rent)
    if room_type:
        q = q.filter(PostedRoom.room_type == room_type)
    rooms = q.order_by(PostedRoom.created_at.desc()).limit(200).all()
    out = []
    for r in rooms:
        owner = db.query(User).filter(User.id == r.owner_id).first()
        owner_roommate = db.query(Roommate).filter(Roommate.user_id == r.owner_id).first()
        out.append(PostedRoomResponse(
            id=r.id, owner_id=r.owner_id, owner_name=owner.full_name if owner else None,
            owner_roommate_id=owner_roommate.id if owner_roommate else None,
            title=r.title, address=r.address, city=r.city, rent=r.rent,
            room_type=r.room_type, amenities=r.amenities or [], description=r.description,
            created_at=r.created_at,
        ))
    return out


@app.get("/roommate-match/posted-rooms/{room_id}", response_model=PostedRoomResponse)
def get_posted_room_detail(
    room_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    room = db.query(PostedRoom).filter(PostedRoom.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    owner = db.query(User).filter(User.id == room.owner_id).first()
    owner_roommate = db.query(Roommate).filter(Roommate.user_id == room.owner_id).first()
    return PostedRoomResponse(
        id=room.id, owner_id=room.owner_id, owner_name=owner.full_name if owner else None,
        owner_roommate_id=owner_roommate.id if owner_roommate else None,
        title=room.title, address=room.address, city=room.city, rent=room.rent,
        room_type=room.room_type, amenities=room.amenities or [], description=room.description,
        created_at=room.created_at,
    )


@app.post("/roommate-match/messages/send", response_model=MessageResponse)
def send_message_to_owner(
    body: SendMessageToOwnerRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Send a message to room owner (e.g. from Find a room). Creates conversation if needed."""
    if body.receiver_id == user.id:
        raise HTTPException(status_code=400, detail="Cannot message yourself")
    receiver = db.query(User).filter(User.id == body.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="User not found")
    conversation_id = f"{min(user.id, body.receiver_id)}_{max(user.id, body.receiver_id)}"
    msg = Message(
        conversation_id=conversation_id,
        sender_id=user.id,
        receiver_id=body.receiver_id,
        roommate_id=None,
        vibe_score=None,
        message=body.message or "Hi, I'm interested in your room.",
        status="sent",
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return MessageResponse(
        id=msg.id, sender_id=msg.sender_id, receiver_id=msg.receiver_id, roommate_id=None,
        vibe_score=None, message=msg.message, status=msg.status, created_at=msg.created_at,
        sender_name=user.full_name, roommate_name=None, conversation_id=conversation_id,
    )


# ---------- Compatibility questions (3 questions before Like/Contact) ----------
COMPATIBILITY_QUESTIONS = [
    {"id": "q1", "text": "How important is quiet time vs social time?", "options": ["Mostly quiet", "Balance", "Very social"]},
    {"id": "q2", "text": "How do you prefer shared spaces?", "options": ["Quiet & minimal interaction", "Friendly but respect privacy", "Very social, love hanging out"]},
    {"id": "q3", "text": "Guest policy preference?", "options": ["Rarely have guests", "Occasional guests OK", "Often have friends over"]},
]


@app.get("/compatibility-questions")
def get_compatibility_questions():
    return {"questions": COMPATIBILITY_QUESTIONS}


@app.post("/compatibility-answers")
def submit_compatibility_answers(
    body: CompatibilityAnswerSubmit,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Submit compatibility answers. After both users complete, creates/activates Connection."""
    existing = db.query(CompatibilityAnswer).filter(
        CompatibilityAnswer.user_id == user.id,
        CompatibilityAnswer.roommate_id == body.roommate_id,
    ).first()
    if existing:
        existing.answers = body.answers
        db.commit()
    else:
        a = CompatibilityAnswer(user_id=user.id, roommate_id=body.roommate_id, answers=body.answers)
        db.add(a)
        db.commit()
    
    # Check if connection exists and update/create it
    target_roommate = db.query(Roommate).filter(Roommate.id == body.roommate_id).first()
    if not target_roommate:
        return {"status": "saved" if not existing else "updated", "connection_active": False}
    
    target_user_id = target_roommate.user_id
    user1_id, user2_id = min(user.id, target_user_id), max(user.id, target_user_id)
    
    # Find existing conversation_id from Message
    conversation_id = f"{user1_id}_{user2_id}_{body.roommate_id}"
    msg = db.query(Message).filter(Message.conversation_id == conversation_id).first()
    if msg:
        conversation_id = msg.conversation_id
    
    # Get or create Connection
    conn = db.query(Connection).filter(
        Connection.user1_id == user1_id,
        Connection.user2_id == user2_id,
    ).first()
    
    was_active = conn.is_active if conn else False
    
    if not conn:
        conn = Connection(
            user1_id=user1_id,
            user2_id=user2_id,
            conversation_id=conversation_id,
            user1_questions_completed=(user.id == user1_id),
            user2_questions_completed=(user.id == user2_id),
            is_active=False,
        )
        db.add(conn)
    else:
        if user.id == user1_id:
            conn.user1_questions_completed = True
        else:
            conn.user2_questions_completed = True
    
    # Activate if both completed
    if conn.user1_questions_completed and conn.user2_questions_completed:
        conn.is_active = True
    
    db.commit()
    db.refresh(conn)
    
    return {
        "status": "saved" if not existing else "updated",
        "connection_active": conn.is_active,
        "connection_id": conn.id,
        "conversation_id": conn.conversation_id,
        "just_activated": conn.is_active and not was_active,
    }


@app.get("/compatibility-answers/check")
def check_compatibility_answered(
    roommate_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    exists = db.query(CompatibilityAnswer).filter(
        CompatibilityAnswer.user_id == user.id,
        CompatibilityAnswer.roommate_id == roommate_id,
    ).first()
    return {"answered": exists is not None}


@app.get("/roommate-match/vibe-with/{other_user_id}", response_model=VibeWithResponse)
def get_vibe_with_user(
    other_user_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Room owner (current user) sees if the other user (seeker) answered vibe questions and their match score."""
    my_roommate = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    if not my_roommate:
        return VibeWithResponse(answered=False)
    answer = db.query(CompatibilityAnswer).filter(
        CompatibilityAnswer.roommate_id == my_roommate.id,
        CompatibilityAnswer.user_id == other_user_id,
    ).first()
    if not answer:
        return VibeWithResponse(answered=False)
    # Compute vibe score if the other user has a roommate profile
    other_roommate = db.query(Roommate).filter(Roommate.user_id == other_user_id).first()
    vibe_score = None
    if other_roommate:
        my_dict = {k: getattr(my_roommate, k) for k in ["sleep_schedule", "food_habit", "cleanliness", "work_hours", "music_preference", "smoking", "drinking", "personality", "interests", "budget_min", "budget_max", "city"]}
        my_dict["personality"] = my_dict.get("personality") or []
        my_dict["interests"] = my_dict.get("interests") or []
        other_dict = {k: getattr(other_roommate, k) for k in ["sleep_schedule", "food_habit", "cleanliness", "work_hours", "music_preference", "smoking", "drinking", "personality", "interests", "budget_min", "budget_max", "city"]}
        other_dict["personality"] = other_dict.get("personality") or []
        other_dict["interests"] = other_dict.get("interests") or []
        vibe_score = pgrm.vibe_score(my_dict, other_dict)
    return VibeWithResponse(answered=True, answers=answer.answers, vibe_score=vibe_score)


# ---------- Connect (score >= 80%) & Messages ----------
@app.post("/roommate-match/connect")
def connect_roommate(
    body: ConnectRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    target_r = db.query(Roommate).filter(Roommate.id == body.roommate_id).first()
    if not target_r:
        raise HTTPException(status_code=404, detail="Roommate not found")
    if target_r.user_id == user.id:
        raise HTTPException(status_code=400, detail="Cannot connect to yourself")
    my_r = db.query(Roommate).filter(Roommate.user_id == user.id).first()
    if not my_r:
        raise HTTPException(status_code=400, detail="Create your profile first")
    my_dict = {k: getattr(my_r, k) for k in ["sleep_schedule", "food_habit", "cleanliness", "work_hours", "music_preference", "smoking", "drinking", "personality", "interests", "budget_min", "budget_max", "city"]}
    my_dict["personality"] = my_dict.get("personality") or []
    my_dict["interests"] = my_dict.get("interests") or []
    target_dict = {k: getattr(target_r, k) for k in ["sleep_schedule", "food_habit", "cleanliness", "work_hours", "music_preference", "smoking", "drinking", "personality", "interests", "budget_min", "budget_max", "city"]}
    target_dict["personality"] = target_dict.get("personality") or []
    target_dict["interests"] = target_dict.get("interests") or []
    vibe = pgrm.vibe_score(my_dict, target_dict)
    if vibe < 80:
        raise HTTPException(status_code=400, detail=f"Vibe score is {vibe:.0f}%. Connect is only available for scores >= 80%.")
    conversation_id = f"{min(user.id, target_r.user_id)}_{max(user.id, target_r.user_id)}_{body.roommate_id}"
    existing = db.query(Message).filter(Message.conversation_id == conversation_id).first()
    if existing:
        return {"message": "Already connected", "vibe_score": vibe, "conversation_id": conversation_id}
    msg = Message(
        conversation_id=conversation_id,
        sender_id=user.id,
        receiver_id=target_r.user_id,
        roommate_id=body.roommate_id,
        vibe_score=vibe,
        message=body.message,
        status="sent",
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {"message": "Connection request sent!", "vibe_score": vibe, "message_id": msg.id, "conversation_id": conversation_id}


@app.get("/roommate-match/messages", response_model=List[MessageResponse])
def get_messages(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    messages = db.query(Message).filter(Message.receiver_id == user.id).order_by(Message.created_at.desc()).all()
    out = []
    for m in messages:
        sender = db.query(User).filter(User.id == m.sender_id).first()
        roommate = db.query(Roommate).filter(Roommate.id == m.roommate_id).first() if m.roommate_id else None
        out.append(MessageResponse(
            id=m.id, sender_id=m.sender_id, receiver_id=m.receiver_id, roommate_id=m.roommate_id,
            vibe_score=m.vibe_score, message=m.message, status=m.status, created_at=m.created_at,
            sender_name=sender.full_name if sender else None, roommate_name=roommate.name if roommate else None,
            conversation_id=m.conversation_id,
        ))
    return out


@app.get("/roommate-match/messages/sent", response_model=List[MessageResponse])
def get_sent_messages(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    messages = db.query(Message).filter(Message.sender_id == user.id).order_by(Message.created_at.desc()).all()
    out = []
    for m in messages:
        receiver = db.query(User).filter(User.id == m.receiver_id).first()
        roommate = db.query(Roommate).filter(Roommate.id == m.roommate_id).first() if m.roommate_id else None
        out.append(MessageResponse(
            id=m.id, sender_id=m.sender_id, receiver_id=m.receiver_id, roommate_id=m.roommate_id,
            vibe_score=m.vibe_score, message=m.message, status=m.status, created_at=m.created_at,
            sender_name=receiver.full_name if receiver else None, roommate_name=roommate.name if roommate else None,
            conversation_id=m.conversation_id,
        ))
    return out


@app.get("/roommate-match/messages/conversations")
def get_conversations(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sent = db.query(Message).filter(Message.sender_id == user.id).all()
    received = db.query(Message).filter(Message.receiver_id == user.id).all()
    by_cid = {}
    for m in sent + received:
        cid = m.conversation_id or f"{min(m.sender_id, m.receiver_id)}_{max(m.sender_id, m.receiver_id)}_{m.roommate_id or ''}"
        if not cid.strip("_"):
            continue
        if not m.conversation_id:
            m.conversation_id = cid
        if cid not in by_cid or m.created_at > by_cid[cid]["last_at"]:
            other_id = m.receiver_id if m.sender_id == user.id else m.sender_id
            other_user = db.query(User).filter(User.id == other_id).first()
            roommate = db.query(Roommate).filter(Roommate.id == m.roommate_id).first() if m.roommate_id else None
            by_cid[cid] = {
                "conversation_id": cid, "other_user_id": other_id, "other_user_name": other_user.full_name if other_user else None,
                "roommate_name": roommate.name if roommate else None, "vibe_score": m.vibe_score,
                "last_message": m.message, "last_at": m.created_at, "last_sender_id": m.sender_id, "unread": False,
            }
    for m in received:
        if m.conversation_id and m.status == "sent":
            if m.conversation_id in by_cid:
                by_cid[m.conversation_id]["unread"] = True
    db.commit()
    list_ = list(by_cid.values())
    list_.sort(key=lambda x: x["last_at"], reverse=True)
    return list_


@app.get("/roommate-match/messages/conversation/{conversation_id}", response_model=List[MessageResponse])
def get_conversation_messages(
    conversation_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id,
        (Message.sender_id == user.id) | (Message.receiver_id == user.id),
    ).order_by(Message.created_at.asc()).all()
    if not messages:
        raise HTTPException(status_code=404, detail="Conversation not found")
    out = []
    for m in messages:
        sender = db.query(User).filter(User.id == m.sender_id).first()
        roommate = db.query(Roommate).filter(Roommate.id == m.roommate_id).first() if m.roommate_id else None
        out.append(MessageResponse(
            id=m.id, sender_id=m.sender_id, receiver_id=m.receiver_id, roommate_id=m.roommate_id,
            vibe_score=m.vibe_score, message=m.message, status=m.status, created_at=m.created_at,
            sender_name=sender.full_name if sender else None, roommate_name=roommate.name if roommate else None,
            conversation_id=m.conversation_id,
        ))
    for m in messages:
        if m.receiver_id == user.id and m.status == "sent":
            m.status = "read"
            m.read_at = datetime.utcnow()
    db.commit()
    return out


@app.post("/roommate-match/messages/reply", response_model=MessageResponse)
def reply_to_message(
    body: ReplyRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    original = db.query(Message).filter(Message.id == body.message_id).first()
    if not original:
        raise HTTPException(status_code=404, detail="Message not found")
    if user.id != original.sender_id and user.id != original.receiver_id:
        raise HTTPException(status_code=403, detail="Not part of this conversation")
    receiver_id = original.receiver_id if original.sender_id == user.id else original.sender_id
    conversation_id = original.conversation_id or f"{min(user.id, receiver_id)}_{max(user.id, receiver_id)}_{original.roommate_id or ''}"
    reply = Message(
        conversation_id=conversation_id, sender_id=user.id, receiver_id=receiver_id,
        roommate_id=original.roommate_id, vibe_score=None, message=body.message, status="sent",
    )
    db.add(reply)
    db.commit()
    db.refresh(reply)
    roommate = db.query(Roommate).filter(Roommate.id == reply.roommate_id).first() if reply.roommate_id else None
    return MessageResponse(
        id=reply.id, sender_id=reply.sender_id, receiver_id=reply.receiver_id, roommate_id=reply.roommate_id,
        vibe_score=reply.vibe_score, message=reply.message, status=reply.status, created_at=reply.created_at,
        sender_name=user.full_name, roommate_name=roommate.name if roommate else None, conversation_id=reply.conversation_id,
    )


@app.put("/roommate-match/messages/{message_id}/read")
def mark_message_read(
    message_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    msg = db.query(Message).filter(Message.id == message_id, Message.receiver_id == user.id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.status = "read"
    msg.read_at = datetime.utcnow()
    db.commit()
    return {"status": "read"}


# ---------- Video Call ----------
@app.post("/video-call/room")
def video_create_room(
    match_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    m = db.query(Match).filter(
        (Match.user1_id == user.id) | (Match.user2_id == user.id),
        Match.id == match_id,
    ).first()
    if not m:
        raise HTTPException(status_code=404, detail="Match not found")
    room = create_room(match_id, user.id)
    return room


@app.get("/video-call/room/{room_id}")
def video_get_room(room_id: str, user: User = Depends(get_current_user)):
    room = get_room(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@app.post("/video-call/room/{room_id}/offer")
def video_set_offer(room_id: str, body: dict, user: User = Depends(get_current_user)):
    if not set_offer(room_id, body.get("sdp", ""), body.get("type", "offer")):
        raise HTTPException(status_code=404, detail="Room not found")
    return {"status": "ok"}


@app.post("/video-call/room/{room_id}/answer")
def video_set_answer(room_id: str, body: dict, user: User = Depends(get_current_user)):
    if not set_answer(room_id, body.get("sdp", ""), body.get("type", "answer")):
        raise HTTPException(status_code=404, detail="Room not found")
    return {"status": "ok"}


@app.post("/video-call/room/{room_id}/ice")
def video_add_ice(room_id: str, body: dict, user: User = Depends(get_current_user)):
    if not add_ice_candidate(room_id, body):
        raise HTTPException(status_code=404, detail="Room not found")
    return {"status": "ok"}


# ---------- Relocation ----------
@app.post("/relocation-intelligence/estimate")
def relocation_estimate(body: RelocationRequest):
    cost = sri.estimate_cost(
        pickup_lat=body.pickup_lat,
        pickup_lon=body.pickup_lon,
        drop_lat=body.drop_lat,
        drop_lon=body.drop_lon,
    )
    return cost


@app.post("/relocation-intelligence/order", response_model=RelocationResponse)
def create_relocation_order(
    body: RelocationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cost = sri.estimate_cost(
        pickup_lat=body.pickup_lat,
        pickup_lon=body.pickup_lon,
        drop_lat=body.drop_lat,
        drop_lon=body.drop_lon,
    )
    order = RelocationOrder(
        user_id=user.id,
        pickup_address=body.pickup_address,
        drop_address=body.drop_address,
        pickup_lat=body.pickup_lat,
        pickup_lon=body.pickup_lon,
        drop_lat=body.drop_lat,
        drop_lon=body.drop_lon,
        estimated_cost=cost.get("estimated_cost"),
        status="pending",
        scheduled_date=body.scheduled_date,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@app.get("/relocation-intelligence/orders", response_model=List[RelocationResponse])
def list_relocation_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(RelocationOrder).filter(RelocationOrder.user_id == user.id).order_by(RelocationOrder.created_at.desc()).all()


# ---------- Chatbot (CHI-Bot) ----------
@app.post("/chatbot", response_model=ChatResponse)
def chatbot(
    body: ChatMessage,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = chi_bot.respond(body.message, context={}, user_id=user.id, recommendations=None)
    # Optional: fetch recommendations based on intent/entities and attach
    recs = None
    if result["intent"] in ("search_property", "get_recommendation") and result.get("entities"):
        e = result["entities"]
        q = db.query(Property).filter(Property.is_available == True)
        if e.get("city"):
            q = q.filter(Property.city.ilike(f"%{e['city']}%"))
        if e.get("max_price"):
            q = q.filter(Property.price <= e["max_price"])
        if e.get("bhk"):
            q = q.filter(Property.bhk >= e["bhk"])
        props = q.limit(5).all()
        recs = [{"id": p.id, "title": p.title, "city": p.city, "price": p.price} for p in props]
        result["recommendations"] = recs
    # Log
    log = ChatLog(user_id=user.id, session_id=body.session_id, role="user", message=body.message, intent=result["intent"], entities=result.get("entities"))
    db.add(log)
    db.add(ChatLog(user_id=user.id, session_id=body.session_id, role="assistant", message=result["reply"], intent=result["intent"]))
    db.commit()
    return ChatResponse(
        reply=result["reply"],
        intent=result["intent"],
        entities=result.get("entities"),
        recommendations=result.get("recommendations"),
    )


# ---------- Recommendation Engine ----------
@app.get("/recommendation-engine/properties", response_model=List[PropertyResponse])
def recommend_properties(
    city: Optional[str] = None,
    max_price: Optional[float] = None,
    limit: int = 10,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(Property).filter(Property.is_available == True)
    if city:
        q = q.filter(Property.city.ilike(f"%{city}%"))
    if max_price is not None:
        q = q.filter(Property.price <= max_price)
    items = q.limit(50).all()
    props = [{"id": p.id, "title": p.title, "city": p.city, "price": p.price, "bhk": p.bhk, "type": p.type, "furnishing": p.furnishing, "amenities": p.amenities or []} for p in items]
    ranked = recommender.recommend_properties(candidates=props, city=city, max_price=max_price, top_k=limit)
    ids = [p["id"] for p in ranked]
    order = {id: i for i, id in enumerate(ids)}
    ordered = sorted(items, key=lambda p: order.get(p.id, 999))
    return ordered[:limit]


# ---------- Payment ----------
@app.post("/payment/create")
def payment_create(
    amount: float,
    order_id: Optional[str] = None,
    payment_type: str = "relocation",
    user: User = Depends(get_current_user),
):
    return create_payment_intent(amount, user.id, order_id, payment_type)


@app.post("/payment/confirm")
def payment_confirm(payment_intent_id: str):
    return confirm_payment(payment_intent_id)


# ---------- Connection Status & Chat/Video Call APIs ----------
@app.get("/roommate-match/connection-status/{other_user_id}")
def get_connection_status(
    other_user_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Check if connection is active (both users completed questions)."""
    user1_id, user2_id = min(user.id, other_user_id), max(user.id, other_user_id)
    conn = db.query(Connection).filter(
        Connection.user1_id == user1_id,
        Connection.user2_id == user2_id,
    ).first()
    
    if not conn:
        return {"is_active": False, "connection_id": None, "conversation_id": None}
    
    return {
        "is_active": conn.is_active,
        "connection_id": conn.id,
        "conversation_id": conn.conversation_id,
        "user1_completed": conn.user1_questions_completed,
        "user2_completed": conn.user2_questions_completed,
    }


@app.get("/roommate-match/connection/{connection_id}/messages")
def get_connection_messages(
    connection_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Get all messages for a connection."""
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn or (conn.user1_id != user.id and conn.user2_id != user.id):
        raise HTTPException(status_code=404, detail="Connection not found")
    
    messages = db.query(Message).filter(
        Message.conversation_id == conn.conversation_id
    ).order_by(Message.created_at.asc()).all()
    
    return [
        {
            "id": m.id,
            "sender_id": m.sender_id,
            "receiver_id": m.receiver_id,
            "message": m.message,
            "created_at": m.created_at.isoformat(),
            "is_me": m.sender_id == user.id,
        }
        for m in messages
    ]


@app.get("/roommate-match/connection-by-conversation/{conversation_id}")
def get_connection_by_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Get connection info by conversation_id."""
    conn = db.query(Connection).filter(Connection.conversation_id == conversation_id).first()
    if not conn or (conn.user1_id != user.id and conn.user2_id != user.id):
        return {"is_active": False, "connection_id": None}
    
    return {
        "is_active": conn.is_active,
        "connection_id": conn.id,
        "conversation_id": conn.conversation_id,
    }


# ---------- WebSocket: Messaging & Video Call Signaling ----------
async def get_user_from_websocket(websocket: WebSocket, db: Session) -> Optional[User]:
    """Extract user from WebSocket query params (token)."""
    token = websocket.query_params.get("token")
    if not token:
        return None
    try:
        from auth import decode_token
        payload = decode_token(token)
        if not payload:
            return None
        user_id = payload.get("sub")
        if not user_id:
            return None
        return db.query(User).filter(User.id == user_id).first()
    except Exception as e:
        print(f"WebSocket auth error: {e}")
        return None


@app.websocket("/ws/chat/{connection_id}")
async def websocket_chat(websocket: WebSocket, connection_id: str, db: Session = Depends(get_db)):
    """WebSocket endpoint for real-time messaging. Always allowed for authenticated users in a conversation."""
    user = await get_user_from_websocket(websocket, db)
    if not user:
        await websocket.close(code=1008, reason="Unauthorized")
        return
    
    # Try to find connection by ID or by conversation_id
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn:
        conn = db.query(Connection).filter(Connection.conversation_id == connection_id).first()
    
    # Determine the other user and conversation_id
    other_user_id = None
    conversation_id = connection_id
    
    if conn:
        if conn.user1_id != user.id and conn.user2_id != user.id:
            await websocket.close(code=1008, reason="Not authorized for this connection")
            return
        other_user_id = conn.user2_id if user.id == conn.user1_id else conn.user1_id
        conversation_id = conn.conversation_id
    else:
        # No connection record - find from messages
        msg = db.query(Message).filter(
            Message.conversation_id == connection_id,
            ((Message.sender_id == user.id) | (Message.receiver_id == user.id))
        ).first()
        if not msg:
            await websocket.close(code=1008, reason="Not authorized for this conversation")
            return
        other_user_id = msg.receiver_id if msg.sender_id == user.id else msg.sender_id
        conversation_id = msg.conversation_id
    
    await manager.connect(websocket, user.id, connection_id)
    
    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("type")
            
            if event_type == "send_message":
                message_text = data.get("message", "").strip()
                if not message_text:
                    continue
                
                # Determine receiver
                receiver_id = other_user_id
                
                # Save message to database
                msg = Message(
                    conversation_id=conversation_id,
                    sender_id=user.id,
                    receiver_id=receiver_id,
                    message=message_text,
                    status="sent",
                )
                db.add(msg)
                db.commit()
                db.refresh(msg)
                
                # Broadcast to all connections in this connection_id
                await manager.broadcast_to_connection({
                    "type": "new_message",
                    "message_id": msg.id,
                    "sender_id": user.id,
                    "receiver_id": receiver_id,
                    "message": message_text,
                    "created_at": msg.created_at.isoformat(),
                }, connection_id)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.websocket("/ws/video/{connection_id}")
async def websocket_video_call(websocket: WebSocket, connection_id: str, db: Session = Depends(get_db)):
    """WebSocket endpoint for video call signaling (WebRTC offer/answer/ICE). Always allowed for authenticated users in a conversation."""
    user = await get_user_from_websocket(websocket, db)
    if not user:
        await websocket.close(code=1008, reason="Unauthorized")
        return
    
    # Try to find connection by ID or by conversation_id
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn:
        conn = db.query(Connection).filter(Connection.conversation_id == connection_id).first()
    
    # If connection exists, verify user belongs to it
    if conn and (conn.user1_id != user.id and conn.user2_id != user.id):
        await websocket.close(code=1008, reason="Not authorized for this connection")
        return
    
    # If no connection record exists, verify user is part of the conversation via messages
    if not conn:
        msg = db.query(Message).filter(
            Message.conversation_id == connection_id,
            ((Message.sender_id == user.id) | (Message.receiver_id == user.id))
        ).first()
        if not msg:
            await websocket.close(code=1008, reason="Not authorized for this conversation")
            return
    
    await manager.connect(websocket, user.id, connection_id)
    
    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("type")
            
            if event_type == "request_video_call":
                # User A requests call - notify User B
                await manager.broadcast_to_connection({
                    "type": "incoming_video_call",
                    "from_user_id": user.id,
                    "from_user_name": user.full_name,
                }, connection_id, exclude_websocket=websocket)
            
            elif event_type == "accept_video_call":
                # User B accepts - notify User A
                await manager.broadcast_to_connection({
                    "type": "video_call_accepted",
                    "from_user_id": user.id,
                }, connection_id, exclude_websocket=websocket)
            
            elif event_type == "reject_video_call":
                # User B rejects - notify User A
                await manager.broadcast_to_connection({
                    "type": "video_call_rejected",
                    "from_user_id": user.id,
                }, connection_id, exclude_websocket=websocket)
            
            elif event_type == "webrtc_offer":
                # WebRTC offer - forward to other user
                await manager.broadcast_to_connection({
                    "type": "webrtc_offer",
                    "offer": data.get("offer"),
                    "from_user_id": user.id,
                }, connection_id, exclude_websocket=websocket)
            
            elif event_type == "webrtc_answer":
                # WebRTC answer - forward to other user
                await manager.broadcast_to_connection({
                    "type": "webrtc_answer",
                    "answer": data.get("answer"),
                    "from_user_id": user.id,
                }, connection_id, exclude_websocket=websocket)
            
            elif event_type == "ice_candidate":
                # ICE candidate - forward to other user
                await manager.broadcast_to_connection({
                    "type": "ice_candidate",
                    "candidate": data.get("candidate"),
                    "from_user_id": user.id,
                }, connection_id, exclude_websocket=websocket)
            
            elif event_type == "end_video_call":
                # End call - notify other user
                await manager.broadcast_to_connection({
                    "type": "video_call_ended",
                    "from_user_id": user.id,
                }, connection_id, exclude_websocket=websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.get("/")
def root():
    if os.path.isdir(os.path.join(os.path.dirname(__file__), "..", "frontend")):
        return RedirectResponse(url="/ui/")
    return {"name": "RoomiAI CHIS API", "version": "1.0.0", "docs": "/api/docs"}


# Serve frontend at /ui (open http://localhost:8000/ui/ in browser)
_frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(_frontend_dir):
    app.mount("/ui", StaticFiles(directory=_frontend_dir, html=True), name="frontend")
