"""
RoomiAI CHIS - Smart Relocation Intelligence (SRI)
Route optimization, cost prediction, load planning.
© Patent-pending.
"""

import math
from typing import List, Dict, Any, Optional, Tuple


class SmartRelocationIntelligence:
    """
    SRI: Cost prediction from distance/volume; route optimization (TSP-style).
    """

    BASE_RATE_PER_KM = 15.0  # INR
    BASE_FEE = 500.0  # INR
    FLOOR_PENALTY = 50.0  # per floor without elevator

    def estimate_cost(
        self,
        distance_km: Optional[float] = None,
        pickup_lat: Optional[float] = None,
        pickup_lon: Optional[float] = None,
        drop_lat: Optional[float] = None,
        drop_lon: Optional[float] = None,
        volume_cbm: float = 1.0,
        floor_pickup: int = 0,
        floor_drop: int = 0,
    ) -> Dict[str, Any]:
        """
        Estimate relocation cost. If lat/lon given, compute haversine distance if distance_km not provided.
        """
        if distance_km is None and pickup_lat is not None and drop_lat is not None:
            distance_km = self._haversine_km(
                pickup_lat, pickup_lon or 0, drop_lat, drop_lon or 0
            )
        distance_km = distance_km or 5.0
        cost = self.BASE_FEE + distance_km * self.BASE_RATE_PER_KM
        cost *= min(2.0, volume_cbm)  # volume factor
        cost += (floor_pickup + floor_drop) * self.FLOOR_PENALTY
        return {
            "estimated_cost": round(cost, 2),
            "distance_km": round(distance_km, 2),
            "currency": "INR",
        }

    @staticmethod
    def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        R = 6371  # Earth radius km
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlam = math.radians(lon2 - lon1)
        a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def optimize_route(
        self,
        pickup_locations: List[Dict[str, Any]],
        drop_location: Dict[str, Any],
    ) -> Tuple[List[Dict[str, Any]], float]:
        """
        TSP-style: order pickups then drop. Each location: {lat, lon, address}.
        Returns (ordered waypoints, total_distance_km).
        """
        if not pickup_locations:
            return [drop_location], 0.0
        # Nearest-neighbour heuristic from first pickup
        waypoints = list(pickup_locations)
        ordered = []
        current = waypoints[0]
        ordered.append(current)
        remaining = waypoints[1:]
        total_km = 0.0
        while remaining:
            best = None
            best_d = float("inf")
            for w in remaining:
                d = self._haversine_km(
                    current.get("lat", 0), current.get("lon", 0),
                    w.get("lat", 0), w.get("lon", 0),
                )
                if d < best_d:
                    best_d = d
                    best = w
            if best:
                total_km += best_d
                current = best
                ordered.append(best)
                remaining.remove(best)
        # Then drop
        total_km += self._haversine_km(
            current.get("lat", 0), current.get("lon", 0),
            drop_location.get("lat", 0), drop_location.get("lon", 0),
        )
        ordered.append(drop_location)
        return ordered, round(total_km, 2)
