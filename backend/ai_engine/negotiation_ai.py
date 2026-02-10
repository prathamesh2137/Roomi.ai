"""
RoomiAI CHIS - Cognitive Rent Negotiation Engine (CRNE)
Reinforcement-learning style price prediction and counter-offer generation.
© Patent-pending.
"""

import math
from typing import List, Dict, Any, Optional, Tuple


class CognitiveRentNegotiationEngine:
    """
    CRNE: Predicts fair rent from property features and generates tenant/landlord
    counter-offers. Simulates RL-style policy (simplified for MVP).
    """

    def __init__(self, discount_factor: float = 0.92, max_rounds: int = 5):
        self.discount_factor = discount_factor
        self.max_rounds = max_rounds

    def fair_rent_predict(
        self,
        listed_price: float,
        city: str,
        area_sqft: Optional[float] = None,
        bhk: Optional[int] = None,
        furnishing: Optional[str] = None,
        amenities: Optional[List[str]] = None,
    ) -> float:
        """
        Predict fair market rent from listing and context.
        MVP: heuristic based on city factor and listed price.
        """
        city_factor = self._city_factor(city)
        area_factor = 1.0
        if area_sqft:
            area_factor = min(1.5, 0.7 + (area_sqft / 1000) * 0.2)
        bhk_factor = 1.0
        if bhk:
            bhk_factor = 0.85 + bhk * 0.08
        furnishing_factor = 1.0
        if furnishing:
            furnishing_factor = {"Furnished": 1.1, "Semi-Furnished": 1.0, "Unfurnished": 0.9}.get(
                furnishing, 1.0
            )
        fair = listed_price * city_factor * area_factor * bhk_factor * furnishing_factor
        return round(fair, 2)

    def _city_factor(self, city: str) -> float:
        """Market trend factor by city (MVP: static)."""
        factors = {
            "Mumbai": 1.05,
            "Bangalore": 1.02,
            "Delhi": 1.0,
            "Hyderabad": 0.98,
            "Chennai": 0.97,
            "Pune": 1.0,
            "Kolkata": 0.95,
        }
        return factors.get(city.strip(), 1.0)

    def tenant_next_offer(
        self,
        listed_price: float,
        current_offer: Optional[float],
        round_num: int,
        fair_rent: float,
    ) -> Tuple[float, str]:
        """
        Tenant policy: start below fair, increment toward fair with rounds.
        Returns (suggested_offer, message).
        """
        if round_num >= self.max_rounds:
            return (fair_rent, "This is my final offer based on market rate.")
        if current_offer is None:
            # First offer: aim for fair * discount
            offer = fair_rent * (self.discount_factor - 0.05)
            msg = f"Based on similar listings in the area, I'd like to propose ₹{offer:,.0f}/month."
            return (round(offer, 2), msg)
        # Move toward fair_rent gradually
        step = (fair_rent - current_offer) * 0.35
        next_offer = min(current_offer + step, fair_rent)
        next_offer = round(next_offer, 2)
        msg = f"I can increase my offer to ₹{next_offer:,.0f}/month. This aligns with current market rates."
        return (next_offer, msg)

    def landlord_counter(
        self,
        listed_price: float,
        tenant_offer: float,
        round_num: int,
        fair_rent: float,
    ) -> Tuple[float, str]:
        """
        Landlord policy: counter above tenant offer but below listed if reasonable.
        """
        if round_num >= self.max_rounds:
            return (fair_rent, "I can go down to this. Final offer.")
        if tenant_offer >= fair_rent * 0.98:
            return (tenant_offer, "We have a deal. I accept your offer.")
        mid = (listed_price + tenant_offer) / 2
        counter = min(mid, fair_rent * 1.02)
        counter = round(counter, 2)
        msg = f"I can come down to ₹{counter:,.0f}/month. Let me know if this works."
        return (counter, msg)

    def process_negotiation_turn(
        self,
        role: str,  # "tenant" | "landlord"
        listed_price: float,
        current_offer: Optional[float],
        history: List[Dict[str, Any]],
        property_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Single negotiation turn: compute fair rent, then next offer and message.
        """
        prop = property_context or {}
        fair_rent = self.fair_rent_predict(
            listed_price,
            prop.get("city", "Delhi"),
            prop.get("area_sqft"),
            prop.get("bhk"),
            prop.get("furnishing"),
            prop.get("amenities"),
        )
        round_num = len(history)

        if role == "tenant":
            offer, message = self.tenant_next_offer(
                listed_price, current_offer, round_num, fair_rent
            )
        else:
            offer, message = self.landlord_counter(
                listed_price, current_offer or listed_price, round_num, fair_rent
            )

        return {
            "offer": offer,
            "message": message,
            "fair_rent": fair_rent,
            "round": round_num + 1,
        }
