"""
RoomiAI CHIS - PostgreSQL Data Models
Cognitive Housing Intelligence System
© All rights reserved. Patent-pending.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey,
    Enum as SQLEnum, JSON, Index
)
from sqlalchemy.orm import relationship, declarative_base
import uuid

Base = declarative_base()

# Use String(36) for IDs so it works with both PostgreSQL and SQLite
def generate_uuid():
    return str(uuid.uuid4())
_id_type = String(36)


class User(Base):
    __tablename__ = "users"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True)
    is_landlord = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    properties = relationship("Property", back_populates="owner_user", foreign_keys="Property.owner_id")
    roommate_profile = relationship("Roommate", back_populates="user", uselist=False)
    posted_rooms = relationship("PostedRoom", back_populates="owner", foreign_keys="PostedRoom.owner_id")
    likes_given = relationship("Like", back_populates="liker", foreign_keys="Like.liker_id")
    matches_as_user1 = relationship("Match", back_populates="user1", foreign_keys="Match.user1_id")
    matches_as_user2 = relationship("Match", back_populates="user2", foreign_keys="Match.user2_id")


class Property(Base):
    __tablename__ = "properties"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    owner_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    title = Column(String(500), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    area = Column(String(200), nullable=True)
    price = Column(Float, nullable=False)
    bhk = Column(Integer, nullable=True)  # 1, 2, 3, 4+
    type = Column(String(50), nullable=False)  # Flat, PG, Hostel
    furnishing = Column(String(50), nullable=True)  # Furnished, Semi-Furnished, Unfurnished
    amenities = Column(JSON, default=list)  # ["parking", "wifi", "ac", ...]
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner_user = relationship("User", back_populates="properties", foreign_keys=[owner_id])
    images = relationship("PropertyImage", back_populates="property")
    negotiations = relationship("Negotiation", back_populates="property")


class PropertyImage(Base):
    __tablename__ = "property_images"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    property_id = Column(_id_type, ForeignKey("properties.id"), nullable=False)
    url = Column(String(1000), nullable=False)
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="images")


class Landlord(Base):
    __tablename__ = "landlords"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    company_name = Column(String(255), nullable=True)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Negotiation(Base):
    __tablename__ = "negotiations"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    property_id = Column(_id_type, ForeignKey("properties.id"), nullable=False)
    tenant_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    listed_price = Column(Float, nullable=False)
    current_offer = Column(Float, nullable=True)
    status = Column(String(50), default="ongoing")  # ongoing, agreed, rejected
    rounds = Column(Integer, default=0)
    history = Column(JSON, default=list)  # [{role, message, offer, timestamp}]
    agreed_price = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    property = relationship("Property", back_populates="negotiations")


class Roommate(Base):
    __tablename__ = "roommates"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user_id = Column(_id_type, ForeignKey("users.id"), nullable=False, unique=True)
    name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=True)
    gender = Column(String(20), nullable=True)
    city = Column(String(100), nullable=False, index=True)
    has_room = Column(Boolean, default=False)  # True = I have a room, looking for roommate; False = I need a room
    # Room details (when has_room=True): complete listing for seekers to find
    room_address = Column(String(500), nullable=True)  # area, landmark, locality
    room_rent = Column(Float, nullable=True)  # rent expected for the room
    room_type = Column(String(50), nullable=True)  # shared, private
    room_amenities = Column(JSON, default=list)  # ["AC", "attached_bathroom", "wifi", ...]
    room_description = Column(Text, nullable=True)
    budget_min = Column(Float, nullable=True)
    budget_max = Column(Float, nullable=True)
    sleep_schedule = Column(String(50), nullable=True)  # early_bird, night_owl, flexible
    food_habit = Column(String(50), nullable=True)  # veg, non_veg, eggetarian
    cleanliness = Column(String(50), nullable=True)  # minimal, moderate, strict
    work_hours = Column(String(50), nullable=True)  # wfh, office, hybrid
    music_preference = Column(String(100), nullable=True)
    smoking = Column(Boolean, default=False)
    drinking = Column(Boolean, default=False)
    personality = Column(JSON, default=list)  # ["introvert", "social", "quiet"]
    interests = Column(JSON, default=list)
    profile_image = Column(String(1000), nullable=True)
    bio = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="roommate_profile")
    vibe_profile = relationship("VibeProfile", back_populates="roommate", uselist=False)


class VibeProfile(Base):
    """Personality graph embedding cache for PGRM."""
    __tablename__ = "vibe_profiles"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    roommate_id = Column(_id_type, ForeignKey("roommates.id"), nullable=False, unique=True)
    embedding = Column(JSON, nullable=True)  # list of floats - personality embedding vector
    feature_hash = Column(String(64), nullable=True)  # for cache invalidation
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    roommate = relationship("Roommate", back_populates="vibe_profile")


class Like(Base):
    __tablename__ = "likes"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    liker_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    liked_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    liker = relationship("User", back_populates="likes_given", foreign_keys=[liker_id])
    liked = relationship("User", foreign_keys=[liked_id])


class Match(Base):
    __tablename__ = "matches"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user1_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    user2_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    vibe_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user1 = relationship("User", back_populates="matches_as_user1", foreign_keys=[user1_id])
    user2 = relationship("User", back_populates="matches_as_user2", foreign_keys=[user2_id])
    video_calls = relationship("VideoCall", back_populates="match")

    __table_args__ = (Index("ix_matches_user1_user2", "user1_id", "user2_id", unique=True),)


class Connection(Base):
    """Tracks when two users are connected and both have completed post-connect questions."""
    __tablename__ = "connections"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user1_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    user2_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    conversation_id = Column(String(255), nullable=False, unique=True, index=True)
    user1_questions_completed = Column(Boolean, default=False)
    user2_questions_completed = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)  # True when both completed questions
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (Index("ix_connections_user1_user2", "user1_id", "user2_id", unique=True),)


class VideoCall(Base):
    __tablename__ = "video_calls"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    match_id = Column(_id_type, ForeignKey("matches.id"), nullable=False)
    initiator_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    status = Column(String(50), default="scheduled")  # scheduled, ongoing, completed, missed
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    match = relationship("Match", back_populates="video_calls")


class PostedRoom(Base):
    """Room posted by user who wants a roommate. One user can post multiple rooms."""
    __tablename__ = "posted_rooms"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    owner_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=True)
    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=False, index=True)
    rent = Column(Float, nullable=False)
    room_type = Column(String(50), nullable=True)  # shared, private
    amenities = Column(JSON, default=list)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="posted_rooms", foreign_keys=[owner_id])


class Message(Base):
    """Roommate-match Connect/messages: first message or reply in a conversation."""
    __tablename__ = "messages"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    conversation_id = Column(String(255), nullable=True, index=True)
    sender_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    receiver_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    roommate_id = Column(_id_type, ForeignKey("roommates.id"), nullable=True)
    vibe_score = Column(Float, nullable=True)
    message = Column(Text, nullable=False)
    status = Column(String(50), default="sent")  # sent, read
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class CompatibilityAnswer(Base):
    """User's compatibility answers for a specific roommate (3-questions flow)."""
    __tablename__ = "compatibility_answers"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    roommate_id = Column(_id_type, ForeignKey("roommates.id"), nullable=False)
    answers = Column(JSON, default=dict)  # { question_id: answer }
    created_at = Column(DateTime, default=datetime.utcnow)


class ChatLog(Base):
    __tablename__ = "chat_logs"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    session_id = Column(String(255), nullable=True)
    role = Column(String(20), nullable=False)  # user, assistant
    message = Column(Text, nullable=False)
    intent = Column(String(100), nullable=True)
    entities = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class RelocationOrder(Base):
    __tablename__ = "relocation_orders"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    pickup_address = Column(String(500), nullable=False)
    drop_address = Column(String(500), nullable=False)
    pickup_lat = Column(Float, nullable=True)
    pickup_lon = Column(Float, nullable=True)
    drop_lat = Column(Float, nullable=True)
    drop_lon = Column(Float, nullable=True)
    estimated_cost = Column(Float, nullable=True)
    final_cost = Column(Float, nullable=True)
    status = Column(String(50), default="pending")  # pending, scheduled, in_progress, completed
    scheduled_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RelocationRoute(Base):
    __tablename__ = "relocation_routes"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    order_id = Column(_id_type, ForeignKey("relocation_orders.id"), nullable=False)
    waypoints = Column(JSON, default=list)  # [{lat, lon, address}]
    total_distance_km = Column(Float, nullable=True)
    estimated_duration_mins = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Payment(Base):
    __tablename__ = "payments"
    id = Column(_id_type, primary_key=True, default=generate_uuid)
    user_id = Column(_id_type, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR")
    status = Column(String(50), default="pending")  # pending, completed, failed, refunded
    payment_type = Column(String(50), nullable=True)  # relocation, subscription, negotiation_fee
    reference_id = Column(String(255), nullable=True)  # stripe/razorpay id
    order_id = Column(_id_type, nullable=True)  # relocation_order_id etc
    created_at = Column(DateTime, default=datetime.utcnow)
