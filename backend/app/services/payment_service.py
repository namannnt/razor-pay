from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from app.models import Payment


class PaymentService:
    """
    Service for payment-related operations including failure classification.
    """
    
    # Failure reason mappings based on Razorpay error codes/messages
    FAILURE_PATTERNS = {
        "upi_timeout": ["timeout", "upi timeout", "bank timeout", "transaction timeout"],
        "card_expired": ["card expired", "expiry date invalid", "card validity"],
        "insufficient_funds": ["insufficient funds", "low balance", "nsf", "declined - insufficient"],
        "fraud_suspected": ["fraud", "suspicious", "blocked by bank", "risk detected"],
        "card_declined": ["card declined", "issuer declined", "authorization failed"],
        "invalid_details": ["invalid card number", "invalid cvv", "wrong otp"],
        "network_error": ["network error", "connection failed", "gateway timeout"],
    }
    
    @classmethod
    def classify_failure_reason(cls, error_message: str, payment_method: str = None) -> str:
        """
        Classify the failure reason based on error message and payment method.
        
        Returns one of:
        - upi_timeout
        - card_expired
        - insufficient_funds
        - fraud_suspected
        - card_declined
        - invalid_details
        - network_error
        - unknown
        """
        if not error_message:
            return "unknown"
        
        error_lower = error_message.lower()
        
        # Check each pattern
        for failure_type, patterns in cls.FAILURE_PATTERNS.items():
            for pattern in patterns:
                if pattern in error_lower:
                    return failure_type
        
        # Additional logic based on payment method
        if payment_method == "upi" and ("timeout" in error_lower or "pending" in error_lower):
            return "upi_timeout"
        
        if payment_method == "card" and ("declined" in error_lower or "failed" in error_lower):
            return "card_declined"
        
        return "unknown"
    
    @classmethod
    def get_recovery_recommendation(cls, failure_reason: str) -> Dict[str, Any]:
        """
        Get recommended recovery action based on failure reason.
        """
        recommendations = {
            "upi_timeout": {
                "action": "payment_link",
                "message": "Send a new payment link via WhatsApp/SMS",
                "priority": "medium",
                "retry_allowed": True,
                "reason": "UPI timeouts are often transient - retry likely to succeed"
            },
            "card_expired": {
                "action": "email_retry",
                "message": "Request customer to update card details via email",
                "priority": "low",
                "retry_allowed": True,
                "reason": "Customer needs to provide updated card information"
            },
            "insufficient_funds": {
                "action": "payment_link",
                "message": "Send payment link with reminder after 24 hours",
                "priority": "medium",
                "retry_allowed": True,
                "reason": "Funds may be available later - schedule retry"
            },
            "fraud_suspected": {
                "action": "manual_review",
                "message": "Escalate to fraud team for manual verification",
                "priority": "high",
                "retry_allowed": False,
                "reason": "Potential fraud - requires human intervention"
            },
            "card_declined": {
                "action": "payment_link",
                "message": "Send alternative payment methods via payment link",
                "priority": "medium",
                "retry_allowed": True,
                "reason": "Customer can try different card or payment method"
            },
            "invalid_details": {
                "action": "whatsapp_message",
                "message": "Send gentle reminder to verify payment details",
                "priority": "low",
                "retry_allowed": True,
                "reason": "Customer may have entered wrong details accidentally"
            },
            "network_error": {
                "action": "payment_link",
                "message": "Send new payment link immediately",
                "priority": "high",
                "retry_allowed": True,
                "reason": "Network issues are transient - immediate retry recommended"
            },
            "unknown": {
                "action": "email_retry",
                "message": "Send generic payment reminder email",
                "priority": "low",
                "retry_allowed": True,
                "reason": "Unknown failure - use conservative approach"
            }
        }
        
        return recommendations.get(failure_reason, recommendations["unknown"])
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_payment_by_id(self, payment_id: int) -> Optional[Payment]:
        """Get a payment by ID."""
        return self.db.query(Payment).filter(Payment.id == payment_id).first()
    
    def get_failed_payments(self, limit: int = 100) -> list:
        """Get all failed payments."""
        return self.db.query(Payment).filter(
            Payment.status == "failed"
        ).order_by(Payment.created_at.desc()).limit(limit).all()
    
    def get_payments_by_customer(self, customer_id: int) -> list:
        """Get all payments for a customer."""
        return self.db.query(Payment).filter(
            Payment.customer_id == customer_id
        ).order_by(Payment.created_at.desc()).all()
    
    def update_payment_status(self, payment_id: int, status: str, failure_reason: str = None) -> bool:
        """Update payment status."""
        payment = self.get_payment_by_id(payment_id)
        if not payment:
            return False
        
        payment.status = status
        if failure_reason:
            payment.failure_reason = failure_reason
        
        self.db.commit()
        self.db.refresh(payment)
        return True