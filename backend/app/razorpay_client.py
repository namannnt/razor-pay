import os
import hmac
import hashlib
import json
from typing import Optional, Dict, Any


class RazorpayClient:
    """
    Razorpay client for payment operations.
    Uses environment variables for API credentials.
    """
    
    def __init__(self):
        self.api_key = os.getenv("RAZORPAY_KEY_ID", "rzp_test_default_key")
        self.api_secret = os.getenv("RAZORPAY_KEY_SECRET", "default_secret")
        self.base_url = "https://api.razorpay.com/v1"
    
    def create_payment_link(
        self,
        amount: float,
        currency: str = "INR",
        customer_email: str = None,
        customer_phone: str = None,
        description: str = None
    ) -> Dict[str, Any]:
        """
        Create a Razorpay payment link.
        
        In production, this would make an actual API call to Razorpay.
        For now, returns a simulated response.
        """
        # Simulated payment link creation
        # In production, use: requests.post(f"{self.base_url}/payment_links", ...)
        
        import uuid
        
        link_id = f"pl_{uuid.uuid4().hex[:12]}"
        
        return {
            "id": link_id,
            "entity": "payment_link",
            "amount": int(amount * 100),  # Razorpay expects amount in paise
            "currency": currency,
            "status": "created",
            "short_url": f"https://rzp.io/i/{uuid.uuid4().hex[:8]}",
            "customer": {
                "email": customer_email,
                "phone": customer_phone
            },
            "description": description or "Payment request",
            "notes": {
                "source": "reviveai_recovery"
            }
        }
    
    def verify_webhook_signature(
        self,
        payload: str,
        signature: str,
        webhook_secret: str = None
    ) -> bool:
        """
        Verify Razorpay webhook signature.
        """
        if not webhook_secret:
            webhook_secret = os.getenv("RAZORPAY_WEBHOOK_SECRET", "whsec_default")
        
        expected_signature = hmac.new(
            webhook_secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected_signature, signature)
    
    def get_payment_details(self, payment_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch payment details from Razorpay.
        """
        # Simulated response
        # In production: requests.get(f"{self.base_url}/payments/{payment_id}")
        
        return {
            "id": payment_id,
            "entity": "payment",
            "amount": 100000,
            "currency": "INR",
            "status": "captured",
            "method": "upi"
        }
    
    def refund_payment(
        self,
        payment_id: str,
        amount: float = None,
        reason: str = None
    ) -> Dict[str, Any]:
        """
        Create a refund for a payment.
        """
        import uuid
        
        refund_id = f"rf_{uuid.uuid4().hex[:12]}"
        
        return {
            "id": refund_id,
            "entity": "refund",
            "payment_id": payment_id,
            "amount": int((amount or 0) * 100),
            "status": "processed",
            "reason": reason or "Requested by customer"
        }