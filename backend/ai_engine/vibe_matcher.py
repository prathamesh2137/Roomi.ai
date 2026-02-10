"""
RoomiAI CHIS - Personality Graph Roommate Matching (PGRM)
Personality embeddings, lifestyle encoding, vibe score (0-100).
© Patent-pending.
"""

import math
from typing import List, Dict, Any, Optional


class PersonalityGraphRoommateMatcher:
    """
    PGRM: Encode lifestyle/personality into vector, compute compatibility (vibe) score.
    Cosine similarity + lifestyle agreement; output 0-100 vibe score.
    """

    LIFESTYLE_KEYS = [
        "sleep_schedule",
        "food_habit",
        "cleanliness",
        "work_hours",
        "music_preference",
        "smoking",
        "drinking",
    ]
    PERSONALITY_DIM = 16

    def __init__(self, alpha: float = 0.6):
        """
        alpha: weight for embedding similarity; (1-alpha) for lifestyle agreement.
        """
        self.alpha = alpha
        self._vocab = self._build_vocab()

    def _build_vocab(self) -> Dict[str, int]:
        """Map categorical values to indices for embedding."""
        vocab = {}
        idx = 0
        for key in self.LIFESTYLE_KEYS:
            vocab[f"{key}_placeholder"] = idx
            idx += 1
        # Common values
        for val in [
            "early_bird", "night_owl", "flexible",
            "veg", "non_veg", "eggetarian",
            "minimal", "moderate", "strict",
            "wfh", "office", "hybrid",
            "rock", "pop", "classical", "none", "any",
        ]:
            if val not in vocab:
                vocab[val] = idx
                idx += 1
        for i in range(20):
            k = f"personality_{i}"
            if k not in vocab:
                vocab[k] = idx
                idx += 1
        return vocab

    def _encode_profile(self, profile: Dict[str, Any]) -> List[float]:
        """
        Encode roommate profile into fixed-dim vector.
        Uses one-hot style + numeric normalization.
        """
        vec = [0.0] * self.PERSONALITY_DIM
        # Sleep
        v = (profile.get("sleep_schedule") or "flexible").lower().replace(" ", "_")
        vec[0] = hash(v) % 100 / 100.0
        # Food
        v = (profile.get("food_habit") or "any").lower().replace(" ", "_")
        vec[1] = hash(v) % 100 / 100.0
        # Cleanliness
        v = (profile.get("cleanliness") or "moderate").lower().replace(" ", "_")
        vec[2] = hash(v) % 100 / 100.0
        # Work
        v = (profile.get("work_hours") or "hybrid").lower().replace(" ", "_")
        vec[3] = hash(v) % 100 / 100.0
        # Music
        v = (profile.get("music_preference") or "any").lower().replace(" ", "_")[:20]
        vec[4] = hash(v) % 100 / 100.0
        # Smoking, drinking
        vec[5] = 1.0 if profile.get("smoking") else 0.0
        vec[6] = 1.0 if profile.get("drinking") else 0.0
        # Budget (normalize to 0-1)
        bmin = profile.get("budget_min") or 0
        bmax = profile.get("budget_max") or 50000
        vec[7] = min(1.0, (bmin + bmax) / 2 / 50000)
        # Personality tags
        traits = profile.get("personality") or []
        for i, t in enumerate(traits[:5]):
            if i + 8 < self.PERSONALITY_DIM:
                vec[8 + i] = hash(str(t).lower()) % 100 / 100.0
        # Interests
        interests = profile.get("interests") or []
        for i, t in enumerate(interests[:3]):
            if i + 13 < self.PERSONALITY_DIM:
                vec[13 + i] = hash(str(t).lower()) % 100 / 100.0
        # L2 normalize
        norm = math.sqrt(sum(x * x for x in vec)) or 1e-9
        return [x / norm for x in vec]

    @staticmethod
    def _cosine_sim(a: List[float], b: List[float]) -> float:
        if len(a) != len(b):
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a)) or 1e-9
        nb = math.sqrt(sum(x * x for x in b)) or 1e-9
        return dot / (na * nb)

    def _lifestyle_agreement(self, p1: Dict[str, Any], p2: Dict[str, Any]) -> float:
        """Binary and categorical agreement score 0-1."""
        score = 0.0
        count = 0
        for key in self.LIFESTYLE_KEYS:
            v1 = p1.get(key)
            v2 = p2.get(key)
            if v1 is not None and v2 is not None:
                count += 1
                if key in ("smoking", "drinking"):
                    score += 1.0 if v1 == v2 else 0.0
                else:
                    score += 1.0 if str(v1).lower() == str(v2).lower() else 0.3
        if count == 0:
            return 0.5
        return score / count

    def vibe_score(self, profile_a: Dict[str, Any], profile_b: Dict[str, Any]) -> float:
        """
        Compute vibe score 0-100: alpha * cosine_sim (scaled to 0-1) + (1-alpha) * lifestyle.
        """
        emb_a = self._encode_profile(profile_a)
        emb_b = self._encode_profile(profile_b)
        sim = self._cosine_sim(emb_a, emb_b)
        # Cosine in [-1,1] -> [0,1]
        sim_scaled = (sim + 1) / 2
        lifestyle = self._lifestyle_agreement(profile_a, profile_b)
        raw = self.alpha * sim_scaled + (1 - self.alpha) * lifestyle
        return round(min(100, max(0, raw * 100)), 2)

    def top_k_roommates(
        self,
        source_profile: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        k: int = 10,
        city_filter: Optional[str] = None,
        budget_overlap: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Return top-k candidates by vibe score. Optional city and budget overlap filter.
        """
        if city_filter:
            candidates = [c for c in candidates if (c.get("city") or "").strip() == city_filter]
        if budget_overlap and source_profile.get("budget_min") and source_profile.get("budget_max"):
            sa, sb = source_profile["budget_min"], source_profile["budget_max"]
            def overlaps(c):
                ca, cb = c.get("budget_min") or 0, c.get("budget_max") or 999999
                return not (sb < ca or sb < cb or cb < sa)
            candidates = [c for c in candidates if overlaps(c)]
        scored = []
        for c in candidates:
            vibe = self.vibe_score(source_profile, c)
            scored.append({**c, "vibe_score": vibe})
        scored.sort(key=lambda x: x["vibe_score"], reverse=True)
        return scored[:k]
