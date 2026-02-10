"""
RoomiAI CHIS - Recommendation Engine
Hybrid property recommendations; integrates with PGRM for roommates.
© Patent-pending.
"""

from typing import List, Dict, Any, Optional


class RecommendationEngine:
    """
    Content-based + simple collaborative style ranking for properties.
    For roommates, delegates to PGRM vibe_matcher.
    """

    def __init__(self, vibe_matcher=None):
        self.vibe_matcher = vibe_matcher

    def recommend_properties(
        self,
        user_preferences: Optional[Dict[str, Any]] = None,
        candidates: List[Dict[str, Any]] = None,
        city: Optional[str] = None,
        max_price: Optional[float] = None,
        min_price: Optional[float] = None,
        bhk: Optional[int] = None,
        property_type: Optional[str] = None,
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Rank and return top-k properties. MVP: filter + content score.
        """
        if not candidates:
            return []
        filtered = candidates
        if city:
            filtered = [p for p in filtered if (p.get("city") or "").strip().lower() == city.strip().lower()]
        if max_price is not None:
            filtered = [p for p in filtered if (p.get("price") or 0) <= max_price]
        if min_price is not None:
            filtered = [p for p in filtered if (p.get("price") or 0) >= min_price]
        if bhk is not None:
            filtered = [p for p in filtered if (p.get("bhk") or 0) >= bhk]
        if property_type:
            filtered = [p for p in filtered if (p.get("type") or "").lower() == property_type.lower()]
        # Content score: prefer furnished, more amenities
        for p in filtered:
            score = 0.0
            if (p.get("furnishing") or "").lower() == "furnished":
                score += 10
            amenities = p.get("amenities") or []
            score += min(20, len(amenities) * 2)
            score += (p.get("bhk") or 0) * 2
            p["_rec_score"] = score
        filtered.sort(key=lambda x: x.get("_rec_score", 0), reverse=True)
        for p in filtered:
            p.pop("_rec_score", None)
        return filtered[:top_k]

    def recommend_roommates(
        self,
        source_profile: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        city: Optional[str] = None,
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        """Use PGRM for roommate recommendations."""
        if self.vibe_matcher is None:
            from ai_engine.vibe_matcher import PersonalityGraphRoommateMatcher
            self.vibe_matcher = PersonalityGraphRoommateMatcher()
        return self.vibe_matcher.top_k_roommates(
            source_profile, candidates, k=top_k, city_filter=city, budget_overlap=True
        )
