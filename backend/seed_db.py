"""
RoomiAI CHIS - Database Seeding Script
Properties and Roommates sample datasets for research & MVP.
"""

import os
import sys

# Ensure backend is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, init_db
from models import User, Property, PropertyImage, Roommate
from auth import get_password_hash


def seed_users(db):
    """Create demo users if not exist."""
    emails = ["tenant@roomiai.demo", "landlord@roomiai.demo", "roommate1@roomiai.demo", "roommate2@roomiai.demo"]
    for email in emails:
        if db.query(User).filter(User.email == email).first():
            continue
        user = User(
            email=email,
            hashed_password=get_password_hash("demo123"),
            full_name=email.split("@")[0].replace(".", " ").title(),
            is_landlord=(email == "landlord@roomiai.demo"),
        )
        db.add(user)
    db.commit()
    print("Users seeded.")


def seed_properties(db):
    """Properties dataset - cities, areas, prices, BHK, type, furnishing, amenities."""
    if db.query(Property).first():
        print("Properties already exist, skipping.")
        return
    owner = db.query(User).filter(User.email == "landlord@roomiai.demo").first()
    if not owner:
        seed_users(db)
        owner = db.query(User).filter(User.email == "landlord@roomiai.demo").first()
    properties_data = [
        {"title": "Spacious 2 BHK in Koramangala", "city": "Bangalore", "area": "Koramangala", "price": 28000, "bhk": 2, "type": "Flat", "furnishing": "Furnished", "amenities": ["wifi", "parking", "ac", "gym"], "latitude": 12.9352, "longitude": 77.6245},
        {"title": "1 BHK near IT Park", "city": "Bangalore", "area": "Whitefield", "price": 18000, "bhk": 1, "type": "Flat", "furnishing": "Semi-Furnished", "amenities": ["wifi", "parking"], "latitude": 12.9698, "longitude": 77.7499},
        {"title": "3 BHK Independent House", "city": "Bangalore", "area": "Indiranagar", "price": 45000, "bhk": 3, "type": "Flat", "furnishing": "Furnished", "amenities": ["wifi", "parking", "ac", "gym", "pool"], "latitude": 12.9784, "longitude": 77.6408},
        {"title": "Cozy PG for Working Professionals", "city": "Bangalore", "area": "HSR Layout", "price": 12000, "bhk": 1, "type": "PG", "furnishing": "Furnished", "amenities": ["wifi", "food", "laundry"], "latitude": 12.9121, "longitude": 77.6446},
        {"title": "2 BHK in Andheri West", "city": "Mumbai", "area": "Andheri West", "price": 45000, "bhk": 2, "type": "Flat", "furnishing": "Furnished", "amenities": ["wifi", "parking", "ac"], "latitude": 19.1334, "longitude": 72.8467},
        {"title": "1 BHK Malad", "city": "Mumbai", "area": "Malad", "price": 25000, "bhk": 1, "type": "Flat", "furnishing": "Unfurnished", "amenities": ["parking"], "latitude": 19.1878, "longitude": 72.8481},
        {"title": "Girls Hostel Bandra", "city": "Mumbai", "area": "Bandra", "price": 15000, "bhk": 1, "type": "Hostel", "furnishing": "Furnished", "amenities": ["wifi", "food", "security"], "latitude": 19.0596, "longitude": 72.8295},
        {"title": "2 BHK Saket", "city": "Delhi", "area": "Saket", "price": 35000, "bhk": 2, "type": "Flat", "furnishing": "Furnished", "amenities": ["wifi", "parking", "ac", "gym"], "latitude": 28.5244, "longitude": 77.2066},
        {"title": "1 BHK Rohini", "city": "Delhi", "area": "Rohini", "price": 18000, "bhk": 1, "type": "Flat", "furnishing": "Semi-Furnished", "amenities": ["wifi", "parking"], "latitude": 28.7511, "longitude": 77.0627},
        {"title": "3 BHK Gachibowli", "city": "Hyderabad", "area": "Gachibowli", "price": 42000, "bhk": 3, "type": "Flat", "furnishing": "Furnished", "amenities": ["wifi", "parking", "ac", "gym"], "latitude": 17.4401, "longitude": 78.3489},
        {"title": "2 BHK Madhapur", "city": "Hyderabad", "area": "Madhapur", "price": 28000, "bhk": 2, "type": "Flat", "furnishing": "Furnished", "amenities": ["wifi", "parking", "ac"], "latitude": 17.4485, "longitude": 78.3908},
        {"title": "PG Kondapur", "city": "Hyderabad", "area": "Kondapur", "price": 10000, "bhk": 1, "type": "PG", "furnishing": "Furnished", "amenities": ["wifi", "food"], "latitude": 17.4842, "longitude": 78.3894},
    ]
    for p in properties_data:
        prop = Property(
            owner_id=owner.id,
            title=p["title"],
            city=p["city"],
            area=p["area"],
            price=p["price"],
            bhk=p["bhk"],
            type=p["type"],
            furnishing=p["furnishing"],
            amenities=p["amenities"],
            latitude=p.get("latitude"),
            longitude=p.get("longitude"),
        )
        db.add(prop)
    db.commit()
    print("Properties seeded.")


def seed_roommates(db):
    """Roommates dataset - name, age, city, budget, sleep, food, cleanliness, work_hours, music, smoking, drinking, personality, interests."""
    if db.query(Roommate).first():
        print("Roommates already exist, skipping.")
        return
    users = db.query(User).filter(User.email.in_(["tenant@roomiai.demo", "roommate1@roomiai.demo", "roommate2@roomiai.demo"])).all()
    if len(users) < 3:
        seed_users(db)
        users = db.query(User).filter(User.email.in_(["tenant@roomiai.demo", "roommate1@roomiai.demo", "roommate2@roomiai.demo"])).all()
    # has_room: True = I have a room; include room_address, room_rent, room_type, room_amenities, room_description
    roommates_data = [
        {"name": "Rahul K", "age": 26, "gender": "Male", "city": "Bangalore", "has_room": False, "budget_min": 12000, "budget_max": 18000, "sleep_schedule": "early_bird", "food_habit": "veg", "cleanliness": "moderate", "work_hours": "wfh", "music_preference": "rock", "smoking": False, "drinking": False, "personality": ["introvert", "quiet"], "interests": ["coding", "gaming"]},
        {"name": "Priya S", "age": 24, "gender": "Female", "city": "Bangalore", "has_room": True, "room_address": "Koramangala 5th Block, near Forum Mall", "room_rent": 18000, "room_type": "shared", "room_amenities": ["AC", "wifi", "attached_bathroom"], "room_description": "Spacious shared room in 3BHK. Peaceful, working professionals preferred.", "budget_min": 15000, "budget_max": 22000, "sleep_schedule": "flexible", "food_habit": "eggetarian", "cleanliness": "strict", "work_hours": "office", "music_preference": "pop", "smoking": False, "drinking": False, "personality": ["social", "organized"], "interests": ["yoga", "reading"]},
        {"name": "Vikram M", "age": 28, "gender": "Male", "city": "Bangalore", "has_room": True, "room_address": "HSR Layout, Sector 2", "room_rent": 22000, "room_type": "private", "room_amenities": ["AC", "wifi", "attached_bathroom", "cupboard"], "room_description": "Private room in 2BHK. Good connectivity, parking available.", "budget_min": 18000, "budget_max": 25000, "sleep_schedule": "night_owl", "food_habit": "non_veg", "cleanliness": "moderate", "work_hours": "hybrid", "music_preference": "any", "smoking": False, "drinking": True, "personality": ["extrovert", "chill"], "interests": ["travel", "movies"]},
        {"name": "Ananya R", "age": 25, "gender": "Female", "city": "Mumbai", "has_room": False, "budget_min": 20000, "budget_max": 30000, "sleep_schedule": "early_bird", "food_habit": "veg", "cleanliness": "strict", "work_hours": "office", "music_preference": "classical", "smoking": False, "drinking": False, "personality": ["quiet", "focused"], "interests": ["music", "cooking"]},
        {"name": "Arjun P", "age": 27, "gender": "Male", "city": "Mumbai", "has_room": True, "room_address": "Andheri West, near station", "room_rent": 25000, "room_type": "shared", "room_amenities": ["AC", "wifi", "geyser"], "room_description": "2BHK flat, one room available. Metro walkable.", "budget_min": 22000, "budget_max": 28000, "sleep_schedule": "flexible", "food_habit": "non_veg", "cleanliness": "moderate", "work_hours": "wfh", "music_preference": "rock", "smoking": False, "drinking": True, "personality": ["social", "sporty"], "interests": ["cricket", "gym"]},
        {"name": "Sneha L", "age": 23, "gender": "Female", "city": "Delhi", "has_room": False, "budget_min": 10000, "budget_max": 15000, "sleep_schedule": "night_owl", "food_habit": "veg", "cleanliness": "moderate", "work_hours": "hybrid", "music_preference": "pop", "smoking": False, "drinking": False, "personality": ["friendly", "creative"], "interests": ["art", "photography"]},
        {"name": "Karan J", "age": 29, "gender": "Male", "city": "Delhi", "has_room": True, "room_address": "Saket, Green Park metro", "room_rent": 28000, "room_type": "private", "room_amenities": ["AC", "wifi", "attached_bathroom", "housekeeping"], "room_description": "Private room in premium 3BHK. Quiet locality.", "budget_min": 25000, "budget_max": 35000, "sleep_schedule": "early_bird", "food_habit": "eggetarian", "cleanliness": "strict", "work_hours": "office", "music_preference": "any", "smoking": False, "drinking": False, "personality": ["organized", "introvert"], "interests": ["reading", "cycling"]},
        {"name": "Neha G", "age": 26, "gender": "Female", "city": "Hyderabad", "has_room": False, "budget_min": 14000, "budget_max": 20000, "sleep_schedule": "flexible", "food_habit": "veg", "cleanliness": "strict", "work_hours": "wfh", "music_preference": "pop", "smoking": False, "drinking": False, "personality": ["social", "clean"], "interests": ["dance", "movies"]},
        {"name": "Rohan T", "age": 24, "gender": "Male", "city": "Hyderabad", "has_room": True, "room_address": "Gachibowli, near Tech Parks", "room_rent": 15000, "room_type": "shared", "room_amenities": ["wifi", "AC"], "room_description": "Shared room in 2BHK. IT folks welcome.", "budget_min": 12000, "budget_max": 18000, "sleep_schedule": "night_owl", "food_habit": "non_veg", "cleanliness": "minimal", "work_hours": "hybrid", "music_preference": "rock", "smoking": False, "drinking": True, "personality": ["chill", "gaming"], "interests": ["gaming", "tech"]},
    ]
    for i, r in enumerate(roommates_data):
        user = users[i % len(users)] if i < len(users) else users[0]
        # Create a user for each roommate if we have fewer users
        if i >= len(users):
            u = User(email=f"roommate{i+1}@roomiai.demo", hashed_password=get_password_hash("demo123"), full_name=r["name"].split()[0])
            db.add(u)
            db.commit()
            db.refresh(u)
            user = u
        rm = Roommate(
            user_id=user.id,
            name=r["name"],
            age=r["age"],
            gender=r["gender"],
            city=r["city"],
            has_room=r.get("has_room", False),
            room_address=r.get("room_address"),
            room_rent=r.get("room_rent"),
            room_type=r.get("room_type"),
            room_amenities=r.get("room_amenities", []),
            room_description=r.get("room_description"),
            budget_min=r["budget_min"],
            budget_max=r["budget_max"],
            sleep_schedule=r["sleep_schedule"],
            food_habit=r["food_habit"],
            cleanliness=r["cleanliness"],
            work_hours=r["work_hours"],
            music_preference=r["music_preference"],
            smoking=r["smoking"],
            drinking=r["drinking"],
            personality=r["personality"],
            interests=r["interests"],
        )
        db.add(rm)
    db.commit()
    print("Roommates seeded.")


def main():
    init_db()
    db = SessionLocal()
    try:
        seed_users(db)
        seed_properties(db)
        seed_roommates(db)
    finally:
        db.close()
    print("Seeding complete.")


if __name__ == "__main__":
    main()
