"""
RoomiAI CHIS - Pydantic Schemas for API
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_validator


# Auth
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: Optional[str] = None
    is_landlord: bool = False


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    phone: Optional[str] = None
    is_landlord: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Properties
class PropertyCreate(BaseModel):
    title: str
    city: str
    area: Optional[str] = None
    price: float
    bhk: Optional[int] = None
    type: str  # Flat, PG, Hostel
    furnishing: Optional[str] = None
    amenities: List[str] = []
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None


class PropertyUpdate(BaseModel):
    """All fields optional for PATCH-style update."""
    title: Optional[str] = None
    city: Optional[str] = None
    area: Optional[str] = None
    price: Optional[float] = None
    bhk: Optional[int] = None
    type: Optional[str] = None
    furnishing: Optional[str] = None
    amenities: Optional[List[str]] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None
    is_available: Optional[bool] = None


class PropertyResponse(BaseModel):
    id: str
    owner_id: Optional[str] = None  # so frontend can show Edit/Delete only to owner
    title: str
    city: str
    area: Optional[str] = None
    price: float
    bhk: Optional[int] = None
    type: str
    furnishing: Optional[str] = None
    amenities: List
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None
    is_available: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Roommates / Vibe
class RoommateCreate(BaseModel):
    name: str
    age: Optional[int] = None
    gender: Optional[str] = None
    city: str
    has_room: bool = False  # True = I have a room, looking for roommate; False = I need a room
    room_address: Optional[str] = None
    room_rent: Optional[float] = None
    room_type: Optional[str] = None  # shared, private
    room_amenities: List[str] = []
    room_description: Optional[str] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    sleep_schedule: Optional[str] = None
    food_habit: Optional[str] = None
    cleanliness: Optional[str] = None
    work_hours: Optional[str] = None
    music_preference: Optional[str] = None
    smoking: bool = False
    drinking: bool = False
    personality: List[str] = []
    interests: List[str] = []
    profile_image: Optional[str] = None
    bio: Optional[str] = None


class RoommateUpdate(BaseModel):
    """All optional – for updating profile / room listing."""
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    city: Optional[str] = None
    has_room: Optional[bool] = None
    room_address: Optional[str] = None
    room_rent: Optional[float] = None
    room_type: Optional[str] = None
    room_amenities: Optional[List[str]] = None
    room_description: Optional[str] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    sleep_schedule: Optional[str] = None
    food_habit: Optional[str] = None
    cleanliness: Optional[str] = None
    work_hours: Optional[str] = None
    music_preference: Optional[str] = None
    smoking: Optional[bool] = None
    drinking: Optional[bool] = None
    personality: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    profile_image: Optional[str] = None
    bio: Optional[str] = None


class RoommateResponse(BaseModel):
    id: str
    user_id: str
    name: str
    age: Optional[int] = None
    city: str
    has_room: bool = False  # True = has room, seeking roommate; False = needs room
    room_address: Optional[str] = None
    room_rent: Optional[float] = None
    room_type: Optional[str] = None
    room_amenities: List = []
    room_description: Optional[str] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    sleep_schedule: Optional[str] = None
    food_habit: Optional[str] = None
    cleanliness: Optional[str] = None
    work_hours: Optional[str] = None
    music_preference: Optional[str] = None
    smoking: bool = False
    drinking: bool = False
    personality: List = []
    interests: List = []
    profile_image: Optional[str] = None
    bio: Optional[str] = None
    created_at: datetime

    @field_validator("room_amenities", "personality", "interests", mode="before")
    @classmethod
    def empty_list_if_none(cls, v):
        return v if v is not None else []

    class Config:
        from_attributes = True


class RoommateWithVibe(RoommateResponse):
    vibe_score: Optional[float] = None


# Negotiation
class NegotiationCreate(BaseModel):
    property_id: str
    tenant_message: Optional[str] = None


class NegotiationMessage(BaseModel):
    message: Optional[str] = None
    offer: Optional[float] = None


class NegotiationResponse(BaseModel):
    id: str
    property_id: str
    listed_price: float
    current_offer: Optional[float] = None
    status: str
    rounds: int
    history: List
    agreed_price: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Match / Like
class LikeRequest(BaseModel):
    liked_user_id: str


class MatchResponse(BaseModel):
    id: str
    user1_id: str
    user2_id: str
    vibe_score: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Chatbot
class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    intent: Optional[str] = None
    entities: Optional[dict] = None
    recommendations: Optional[List] = None


# Relocation
class RelocationRequest(BaseModel):
    pickup_address: str
    drop_address: str
    pickup_lat: Optional[float] = None
    pickup_lon: Optional[float] = None
    drop_lat: Optional[float] = None
    drop_lon: Optional[float] = None
    scheduled_date: Optional[datetime] = None


class RelocationResponse(BaseModel):
    id: str
    pickup_address: str
    drop_address: str
    estimated_cost: Optional[float] = None
    status: str
    scheduled_date: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Compatibility (before contact / video call)
class CompatibilityAnswerSubmit(BaseModel):
    roommate_id: str
    answers: dict


# Posted rooms (multiple rooms per user)
class PostedRoomCreate(BaseModel):
    title: Optional[str] = None
    address: Optional[str] = None
    city: str
    rent: float
    room_type: Optional[str] = None  # shared, private
    amenities: List[str] = []
    description: Optional[str] = None


class PostedRoomResponse(BaseModel):
    id: str
    owner_id: str
    owner_name: Optional[str] = None
    owner_roommate_id: Optional[str] = None  # so seeker can submit vibe answers before messaging
    title: Optional[str] = None
    address: Optional[str] = None
    city: str
    rent: float
    room_type: Optional[str] = None
    amenities: List
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class VibeWithResponse(BaseModel):
    answered: bool
    answers: Optional[dict] = None
    vibe_score: Optional[float] = None


class SendMessageToOwnerRequest(BaseModel):
    receiver_id: str  # room owner user id
    message: str


# Connect / Messages (score >= 80%)
class ConnectRequest(BaseModel):
    roommate_id: str
    message: Optional[str] = None


class MessageResponse(BaseModel):
    id: str
    sender_id: str
    receiver_id: str
    roommate_id: Optional[str] = None
    vibe_score: Optional[float] = None
    message: Optional[str] = None
    status: str
    created_at: datetime
    sender_name: Optional[str] = None
    roommate_name: Optional[str] = None
    conversation_id: Optional[str] = None

    class Config:
        from_attributes = True


class ReplyRequest(BaseModel):
    message_id: str
    message: str


# Cognitive Search
class CognitiveSearchRequest(BaseModel):
    query: Optional[str] = None
    city: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    bhk: Optional[int] = None
    type: Optional[str] = None
    search_type: str = "properties"  # properties | roommates
