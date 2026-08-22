from datetime import datetime, time
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from app.models import Payment, RecoveryAction, Customer


class PolicyEngine:
    """
    Policy engine for enforcing guardrails on recovery actions.
    - Max 3 retries per day per payment
    - No contact during quiet hours (9 PM - 8 AM)
    - Fraud cases auto-escalate
    """
    
    MAX_RETRIES_PER_DAY = 3
    QUIET_HOUR_START = 21  # 9 PM
    QUIET_HOUR_END = 8     # 8 AM
    
    def __init__(self, db: Session):
        self.db = db
    
    def can_retry_payment(self, payment_id: int) -> tuple[bool, str]:
        """Check if a payment can be retried based on policy."""
        payment = self.db.query(Payment).filter(Payment.id == payment_id).first()
        if not payment:
            return False, "Payment not found"
        
        # Check if fraud suspected - auto escalate
        if payment.failure_reason == "fraud_suspected":
            return False, "Fraud case - requires manual review"
        
        # Count retries today
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        retries_today = self.db.query(RecoveryAction).filter(
            RecoveryAction.payment_id == payment_id,
            RecoveryAction.created_at >= today_start
        ).count()
        
        if retries_today >= self.MAX_RETRIES_PER_DAY:
            return False, f"Max retries ({self.MAX_RETRIES_PER_DAY}) reached for today"
        
        return True, "Retry allowed"
    
    def is_quiet_hours(self) -> bool:
        """Check if current time is within quiet hours."""
        current_hour = datetime.now().hour
        return current_hour >= self.QUIET_HOUR_START or current_hour < self.QUIET_HOUR_END
    
    def can_contact_customer(self, customer_id: int) -> tuple[bool, str]:
        """Check if we can contact the customer right now."""
        if self.is_quiet_hours():
            return False, "Quiet hours - no contact allowed (9 PM - 8 AM)"
        
        # Check if customer has opted out (could be extended with customer preferences)
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return False, "Customer not found"
        
        return True, "Contact allowed"
    
    def should_escalate(self, payment: Payment) -> bool:
        """Determine if a case should be escalated."""
        # Auto-escalate fraud cases
        if payment.failure_reason == "fraud_suspected":
            return True
        
        # Escalate high-value transactions (> 50000 INR)
        if payment.amount > 50000:
            return True
        
        # Escalate after max retries exhausted
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        retries_today = self.db.query(RecoveryAction).filter(
            RecoveryAction.payment_id == payment.id,
            RecoveryAction.created_at >= today_start
        ).count()
        
        if retries_today >= self.MAX_RETRIES_PER_DAY:
            return True
        
        return False
    
    def get_next_retry_time(self) -> datetime:
        """Get the next allowed retry time."""
        now = datetime.now()
        
        if self.is_quiet_hours():
            # If in quiet hours, schedule for 8 AM tomorrow
            if now.hour >= self.QUIET_HOUR_START:
                next_allowed = now.replace(hour=self.QUIET_HOUR_END, minute=0, second=0, microsecond=0)
                next_allowed = next_allowed.replace(day=now.day + 1)
            else:
                # Before 8 AM, wait until 8 AM today
                next_allowed = now.replace(hour=self.QUIET_HOUR_END, minute=0, second=0, microsecond=0)
            return next_allowed
        
        return now
    
    def classify_priority(self, payment: Payment) -> str:
        """Classify recovery priority based on amount and failure reason."""
        if payment.failure_reason == "fraud_suspected":
            return "high"
        
        if payment.amount > 25000:
            return "high"
        elif payment.amount > 5000:
            return "medium"
        else:
            return "low"
    
    def get_policy_info(self) -> Dict[str, Any]:
        """Return current policy configuration."""
        return {
            "max_retries_per_day": self.MAX_RETRIES_PER_DAY,
            "quiet_hours": f"{self.QUIET_HOUR_START}:00 - {self.QUIET_HOUR_END}:00",
            "is_currently_quiet_hours": self.is_quiet_hours(),
            "auto_escalate_fraud": True,
            "high_value_threshold": 50000
        }