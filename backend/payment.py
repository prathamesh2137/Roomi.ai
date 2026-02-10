"""
RoomiAI CHIS - Payment Service
Stripe-compatible interface; MVP uses placeholder.
"""

import os
from typing import Optional, Dict, Any


def create_payment_intent(
    amount_inr: float,
    user_id: str,
    order_id: Optional[str] = None,
    payment_type: str = "relocation",
) -> Dict[str, Any]:
    """
    Create payment intent (Stripe). MVP: return client_secret placeholder.
    """
    stripe_key = os.getenv("STRIPE_SECRET_KEY")
    if stripe_key:
        try:
            import stripe
            stripe.api_key = stripe_key
            intent = stripe.PaymentIntent.create(
                amount=int(amount_inr * 100),  # paise
                currency="inr",
                metadata={"user_id": user_id, "order_id": order_id or "", "type": payment_type},
            )
            return {
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "status": "requires_payment_method",
            }
        except Exception as e:
            return {"error": str(e), "status": "error"}
    # MVP: no Stripe key
    return {
        "client_secret": "pi_mvp_placeholder_secret",
        "payment_intent_id": "pi_mvp_placeholder",
        "status": "requires_payment_method",
    }


def confirm_payment(payment_intent_id: str) -> Dict[str, Any]:
    """Confirm payment. MVP: simulate success."""
    if payment_intent_id == "pi_mvp_placeholder":
        return {"status": "succeeded", "id": payment_intent_id}
    if os.getenv("STRIPE_SECRET_KEY"):
        try:
            import stripe
            stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {"status": intent.status, "id": intent.id}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    return {"status": "succeeded", "id": payment_intent_id}
