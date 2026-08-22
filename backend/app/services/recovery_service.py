from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import Payment, RecoveryAction, Customer
from app.services.payment_service import PaymentService
from app.policy_engine import PolicyEngine
from app.razorpay_client import RazorpayClient


class RecoveryService:
    """
    Service for executing recovery actions on failed payments.
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.payment_service = PaymentService(db)
        self.policy_engine = PolicyEngine(db)
        self.razorpay_client = RazorpayClient()
    
    def classify_and_recommend(self, payment_id: int) -> Optional[Dict[str, Any]]:
        """
        Classify failure reason and recommend recovery action.
        """
        payment = self.payment_service.get_payment_by_id(payment_id)
        if not payment:
            return None
        
        # Classify failure reason
        failure_reason = payment.failure_reason or "unknown"
        
        # Get recommendation
        recommendation = PaymentService.get_recovery_recommendation(failure_reason)
        
        # Get priority from policy engine
        priority = self.policy_engine.classify_priority(payment)
        
        return {
            "payment_id": payment.id,
            "failure_reason": failure_reason,
            "recommended_action": recommendation["action"],
            "priority": priority,
            "reason": recommendation["reason"],
            "message": recommendation["message"],
            "retry_allowed": recommendation["retry_allowed"]
        }
    
    def execute_recovery(self, payment_id: int, action_type: str = None) -> Dict[str, Any]:
        """
        Execute a recovery action for a failed payment.
        """
        payment = self.payment_service.get_payment_by_id(payment_id)
        if not payment:
            return {"success": False, "error": "Payment not found"}
        
        if payment.status != "failed":
            return {"success": False, "error": "Payment is not in failed status"}
        
        # Check policy constraints
        can_retry, policy_message = self.policy_engine.can_retry_payment(payment_id)
        if not can_retry:
            return {"success": False, "error": policy_message}
        
        # If no action type specified, get recommendation
        if not action_type:
            recommendation = self.classify_and_recommend(payment_id)
            if recommendation:
                action_type = recommendation["recommended_action"]
            else:
                action_type = "email_retry"
        
        # Check if we can contact customer
        can_contact, contact_message = self.policy_engine.can_contact_customer(payment.customer_id)
        
        # Create recovery action record
        recovery_action = RecoveryAction(
            payment_id=payment_id,
            customer_id=payment.customer_id,
            action_type=action_type,
            status="pending",
            retry_count=0
        )
        
        # Schedule based on quiet hours
        if not can_contact and action_type in ["whatsapp_message", "call_scheduled"]:
            recovery_action.status = "scheduled"
            recovery_action.scheduled_at = self.policy_engine.get_next_retry_time()
            self.db.add(recovery_action)
            self.db.commit()
            self.db.refresh(recovery_action)
            
            return {
                "success": True,
                "message": f"Recovery action scheduled for {recovery_action.scheduled_at}",
                "action_id": recovery_action.id,
                "scheduled": True
            }
        
        # Execute the action
        result = self._execute_action(action_type, payment, recovery_action)
        
        recovery_action.status = result.get("status", "completed")
        recovery_action.result = result.get("message", "")
        recovery_action.sent_at = datetime.utcnow()
        recovery_action.retry_count = 1
        
        self.db.add(recovery_action)
        self.db.commit()
        self.db.refresh(recovery_action)
        
        return {
            "success": True,
            "message": result.get("message", "Recovery action executed"),
            "action_id": recovery_action.id,
            "action_type": action_type,
            "scheduled": False
        }
    
    def _execute_action(self, action_type: str, payment: Payment, recovery_action: RecoveryAction) -> Dict[str, Any]:
        """
        Execute a specific recovery action.
        """
        customer = self.db.query(Customer).filter(Customer.id == payment.customer_id).first()
        
        if action_type == "payment_link":
            # Create Razorpay payment link
            try:
                link_data = self.razorpay_client.create_payment_link(
                    amount=payment.amount,
                    currency=payment.currency,
                    customer_email=customer.email,
                    customer_phone=customer.phone,
                    description=f"Retry payment for order #{payment.id}"
                )
                
                return {
                    "status": "sent",
                    "message": f"Payment link created: {link_data.get('short_url', 'N/A')}",
                    "link_data": link_data
                }
            except Exception as e:
                return {
                    "status": "failed",
                    "message": f"Failed to create payment link: {str(e)}"
                }
        
        elif action_type == "whatsapp_message":
            # Simulate WhatsApp message (integrate with WhatsApp Business API in production)
            return {
                "status": "sent",
                "message": f"WhatsApp message sent to {customer.phone or customer.email}"
            }
        
        elif action_type == "email_retry":
            # Simulate email (integrate with email service in production)
            return {
                "status": "sent",
                "message": f"Recovery email sent to {customer.email}"
            }
        
        elif action_type == "call_scheduled":
            return {
                "status": "scheduled",
                "message": "Callback scheduled for customer support"
            }
        
        elif action_type == "manual_review":
            return {
                "status": "escalated",
                "message": "Case escalated for manual review"
            }
        
        else:
            return {
                "status": "failed",
                "message": f"Unknown action type: {action_type}"
            }
    
    def get_recovery_history(self, payment_id: int) -> List[Dict[str, Any]]:
        """
        Get recovery action history for a payment.
        """
        actions = self.db.query(RecoveryAction).filter(
            RecoveryAction.payment_id == payment_id
        ).order_by(RecoveryAction.created_at.desc()).all()
        
        return [
            {
                "id": action.id,
                "action_type": action.action_type,
                "status": action.status,
                "retry_count": action.retry_count,
                "result": action.result,
                "created_at": action.created_at.isoformat(),
                "sent_at": action.sent_at.isoformat() if action.sent_at else None
            }
            for action in actions
        ]
    
    def get_pending_actions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get pending/scheduled recovery actions.
        """
        actions = self.db.query(RecoveryAction).filter(
            RecoveryAction.status.in_(["pending", "scheduled"])
        ).order_by(RecoveryAction.created_at.asc()).limit(limit).all()
        
        return [
            {
                "id": action.id,
                "payment_id": action.payment_id,
                "customer_id": action.customer_id,
                "action_type": action.action_type,
                "status": action.status,
                "scheduled_at": action.scheduled_at.isoformat() if action.scheduled_at else None,
                "created_at": action.created_at.isoformat()
            }
            for action in actions
        ]