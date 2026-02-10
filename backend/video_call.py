"""
RoomiAI CHIS - Video Call (WebRTC signaling)
Match-based video call scheduling and signaling via Socket.IO.
© Patent-pending.
"""

from typing import Optional, Dict, Any
from datetime import datetime

# In production: use python-socketio AsyncServer for multi-node signaling.
# MVP: in-memory signaling store; frontend uses Socket.IO client to connect to Node/socket.io server
# or we expose REST endpoints for offer/answer/ICE for minimal MVP.

SIGNALING_STORE: Dict[str, Dict[str, Any]] = {}


def create_room(match_id: str, initiator_id: str) -> Dict[str, Any]:
    """Create a video call room for a match. Returns room_id and join token."""
    room_id = f"room_{match_id}"
    SIGNALING_STORE[room_id] = {
        "match_id": match_id,
        "initiator_id": initiator_id,
        "created_at": datetime.utcnow().isoformat(),
        "offer": None,
        "answer": None,
        "ice_candidates": [],
    }
    return {"room_id": room_id, "match_id": match_id}


def get_room(room_id: str) -> Optional[Dict[str, Any]]:
    return SIGNALING_STORE.get(room_id)


def set_offer(room_id: str, sdp: str, type_: str = "offer") -> bool:
    room = SIGNALING_STORE.get(room_id)
    if not room:
        return False
    room["offer"] = {"type": type_, "sdp": sdp}
    return True


def set_answer(room_id: str, sdp: str, type_: str = "answer") -> bool:
    room = SIGNALING_STORE.get(room_id)
    if not room:
        return False
    room["answer"] = {"type": type_, "sdp": sdp}
    return True


def add_ice_candidate(room_id: str, candidate: Dict[str, Any]) -> bool:
    room = SIGNALING_STORE.get(room_id)
    if not room:
        return False
    room.setdefault("ice_candidates", []).append(candidate)
    return True
