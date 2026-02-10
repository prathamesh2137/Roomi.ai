"""
RoomiAI CHIS - Conversational Housing Intelligence Bot (CHI-Bot)
NLP-style intent detection and context-aware dialogue.
© Patent-pending.
"""

import re
from typing import List, Dict, Any, Optional, Tuple


class ConversationalHousingIntelligenceBot:
    """
    CHI-Bot: Intent detection (keyword/regex for MVP), slot filling, response generation.
    Converts chat to structured decisions and personalized recommendations.
    """

    INTENTS = [
        "search_property",
        "search_roommate",
        "negotiate_rent",
        "get_recommendation",
        "relocation_help",
        "faq",
        "greeting",
        "goodbye",
        "unknown",
    ]

    def __init__(self):
        self._patterns = self._build_intent_patterns()

    def _build_intent_patterns(self) -> Dict[str, List[str]]:
        return {
            "greeting": [
                r"\b(hi|hello|hey|good morning|good evening)\b",
                r"\bnamaste\b",
            ],
            "goodbye": [
                r"\b(bye|goodbye|see you|thanks bye)\b",
            ],
            "search_property": [
                r"\b(flat|house|property|rent|pg|hostel)\b",
                r"\b(looking for|find|search)\s+(a |an )?(flat|house|property|pg)\b",
                r"\b(1 bhk|2 bhk|3 bhk|bedroom)\b",
                r"\b(in|at)\s+(\w+)\b",  # city
            ],
            "search_roommate": [
                r"\b(roommate|room mate|flatmate)\b",
                r"\b(match|compatible|vibe)\b",
                r"\b(looking for someone|find a roommate)\b",
            ],
            "negotiate_rent": [
                r"\b(negotiate|bargain|deal|reduce|lower)\s*(rent|price)?\b",
                r"\b(can you reduce|discount|offer)\b",
            ],
            "get_recommendation": [
                r"\b(recommend|suggest|best)\b",
                r"\b(what do you suggest|any suggestions)\b",
            ],
            "relocation_help": [
                r"\b(relocation|moving|shift|porter|packers)\b",
                r"\b(move my stuff|shift house)\b",
            ],
            "faq": [
                r"\b(how does|what is|how to|help)\b",
                r"\b(charges|fee|cost)\b",
            ],
        }

    def detect_intent(self, message: str, context: Optional[Dict[str, Any]] = None) -> Tuple[str, float, Dict[str, Any]]:
        """
        Detect intent and extract entities. Returns (intent, confidence, entities).
        """
        msg = (message or "").strip().lower()
        entities = {}
        # City: "in Mumbai", "at Bangalore"
        city_match = re.search(r"\b(?:in|at)\s+([a-z]+(?:\s+[a-z]+)?)\b", msg, re.I)
        if city_match:
            entities["city"] = city_match.group(1).strip()
        # Budget: "under 25k", "20-30k", "25000"
        budget_match = re.search(r"(?:under|below)\s*(\d+)\s*k?", msg, re.I)
        if budget_match:
            entities["max_price"] = float(budget_match.group(1)) * 1000
        budget_range = re.search(r"(\d+)\s*[-–]\s*(\d+)\s*k?", msg, re.I)
        if budget_range:
            entities["min_price"] = float(budget_range.group(1)) * 1000
            entities["max_price"] = float(budget_range.group(2)) * 1000
        # BHK
        bhk_match = re.search(r"\b([1-4])\s*bhk\b", msg, re.I)
        if bhk_match:
            entities["bhk"] = int(bhk_match.group(1))
        # Intent by pattern match
        best_intent = "unknown"
        best_score = 0.0
        for intent, patterns in self._build_intent_patterns().items():
            for pat in patterns:
                if re.search(pat, msg, re.I):
                    best_intent = intent
                    best_score = 0.85
                    break
            if best_intent != "unknown":
                break
        if best_intent == "unknown" and len(msg) > 2:
            best_score = 0.3
        return (best_intent, best_score, entities)

    def respond(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        recommendations: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """
        Generate bot response: intent, reply text, entities, and optional recommendations.
        """
        intent, confidence, entities = self.detect_intent(message, context)
        ctx = context or {}
        ctx.update(entities)
        reply = self._generate_reply(intent, entities, ctx, recommendations)
        return {
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
            "reply": reply,
            "recommendations": recommendations if recommendations else None,
        }

    def _generate_reply(
        self,
        intent: str,
        entities: Dict[str, Any],
        context: Dict[str, Any],
        recommendations: Optional[List] = None,
    ) -> str:
        if intent == "greeting":
            return "Hello! I'm CHI-Bot, your housing assistant. You can ask me to find properties, match roommates, negotiate rent, or plan relocation. How can I help?"
        if intent == "goodbye":
            return "Goodbye! Feel free to return when you need housing help."
        if intent == "search_property":
            city = entities.get("city", "your preferred city")
            bhk = entities.get("bhk", "")
            bhk_str = f" {bhk} BHK" if bhk else ""
            return f"I'll find properties{bhk_str} in {city}. Here are some options." + (
                f" Found {len(recommendations)} listings." if recommendations else ""
            )
        if intent == "search_roommate":
            return "I'll match you with roommates based on lifestyle and vibe. Here are your top matches." + (
                f" Found {len(recommendations)} profiles." if recommendations else ""
            )
        if intent == "negotiate_rent":
            return "Use the AI Negotiation feature from the property page. I can suggest a fair rent and help you with counter-offers."
        if intent == "get_recommendation":
            return "Here are my personalized recommendations for you." + (
                f" {len(recommendations)} results." if recommendations else ""
            )
        if intent == "relocation_help":
            return "You can book a relocation service from the Relocation section. I'll optimize the route and give you a cost estimate."
        if intent == "faq":
            return "RoomiAI helps you search properties, match roommates by vibe, negotiate rent with AI, and plan relocation. Charges depend on the service—check the Pricing page."
        return "I'm not sure I understood. You can ask me to search properties, find roommates, negotiate rent, or plan relocation. Try: 'Find a 2 BHK in Bangalore' or 'Match me with roommates'."
