from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime
import json

from app.database import get_db
from app.models import Payment, Customer, Dispute
from app.schemas import APIResponse
from app.razorpay_client import RazorpayClient
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@router.post("/razorpay")
async def handle_razorpay_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Handle incoming Razorpay webhooks.
    
    Events handled:
    - payment.captured
    - payment.failed
    - payment.refunded
    - dispute.created
    - dispute.resolved
    """
    body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    
    # Verify webhook signature
    client = RazorpayClient()
    
    # In production, verify signature:
    # if not client.verify_webhook_signature(body.decode(), signature):
    #     raise HTTPException(status_code=400, detail="Invalid webhook signature")
    
    try:
        payload = json.loads(body.decode())
        event = payload.get("event", {}).get("entity", {}).get("event", "")
        payment_data = payload.get("payload", {})
        
        # Route to appropriate handler
        if event == "payment.captured":
            return await handle_payment_captured(payment_data, db)
        elif event == "payment.failed":
            return await handle_payment_failed(payment_data, db)
        elif event == "payment.refunded":
            return await handle_payment_refunded(payment_data, db)
        elif event == "dispute.created":
            return await handle_dispute_created(payment_data, db)
        elif event == "dispute.resolved":
            return await handle_dispute_resolved(payment_data, db)
        else:
            return {"status": "ignored", "event": event}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Webhook processing error: {str(e)}")


async def handle_payment_captured(payment_data: dict, db: Session):
    """Handle payment captured event."""
    razorpay_payment = payment_data.get("payment", {}).get("entity", {})
    razorpay_id = razorpay_payment.get("id")
    
    # Find our payment record
    payment = db.query(Payment).filter(
        Payment.razorpay_payment_id == razorpay_id
    ).first()
    
    if payment:
        payment.status = "captured"
        payment.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(payment)
        
        return {
            "success": True,
            "message": f"Payment {payment.id} marked as captured",
            "payment_id": payment.id
        }
    
    # Create new payment record if not found
    customer_email = razorpay_payment.get("email")
    if customer_email:
        customer = db.query(Customer).filter(Customer.email == customer_email).first()
        if not customer:
            customer = Customer(
                name=razorpay_payment.get("contact", "Unknown"),
                email=customer_email,
                phone=razorpay_payment.get("contact")
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
        
        amount = razorpay_payment.get("amount", 0) / 100  # Convert from paise
        
        new_payment = Payment(
            razorpay_payment_id=razorpay_id,
            customer_id=customer.id,
            amount=amount,
            currency=razorpay_payment.get("currency", "INR"),
            status="captured",
            payment_method=razorpay_payment.get("method")
        )
        db.add(new_payment)
        db.commit()
        db.refresh(new_payment)
        
        return {
            "success": True,
            "message": f"New payment created: {new_payment.id}",
            "payment_id": new_payment.id
        }
    
    return {"success": False, "message": "Customer not found"}


async def handle_payment_failed(payment_data: dict, db: Session):
    """Handle payment failed event."""
    razorpay_payment = payment_data.get("payment", {}).get("entity", {})
    razorpay_id = razorpay_payment.get("id")
    failure_reason = razorpay_payment.get("failure_reason", "unknown")
    failure_description = razorpay_payment.get("failure_description", "")
    
    # Classify failure reason
    classified_reason = PaymentService.classify_failure_reason(
        failure_description,
        razorpay_payment.get("method")
    )
    
    # Find and update payment
    payment = db.query(Payment).filter(
        Payment.razorpay_payment_id == razorpay_id
    ).first()
    
    if payment:
        payment.status = "failed"
        payment.failure_reason = classified_reason
        payment.metadata_json = json.dumps({
            "failure_description": failure_description,
            "raw_reason": failure_reason
        })
        payment.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(payment)
        
        return {
            "success": True,
            "message": f"Payment {payment.id} marked as failed ({classified_reason})",
            "payment_id": payment.id,
            "failure_reason": classified_reason
        }
    
    return {"success": False, "message": "Payment not found"}


async def handle_payment_refunded(payment_data: dict, db: Session):
    """Handle payment refunded event."""
    razorpay_payment = payment_data.get("payment", {}).get("entity", {})
    razorpay_id = razorpay_payment.get("id")
    
    payment = db.query(Payment).filter(
        Payment.razorpay_payment_id == razorpay_id
    ).first()
    
    if payment:
        payment.status = "refunded"
        payment.updated_at = datetime.utcnow()
        db.commit()
        
        return {
            "success": True,
            "message": f"Payment {payment.id} marked as refunded",
            "payment_id": payment.id
        }
    
    return {"success": False, "message": "Payment not found"}


async def handle_dispute_created(payment_data: dict, db: Session):
    """Handle dispute created event."""
    dispute_data = payment_data.get("dispute", {}).get("entity", {})
    razorpay_dispute_id = dispute_data.get("id")
    razorpay_payment_id = dispute_data.get("payment_id")
    
    # Find associated payment
    payment = db.query(Payment).filter(
        Payment.razorpay_payment_id == razorpay_payment_id
    ).first()
    
    if not payment:
        return {"success": False, "message": "Payment not found for dispute"}
    
    # Determine dispute type
    dispute_type = "fraudulent"  # Default
    reason = dispute_data.get("reason", "").lower()
    
    if "not received" in reason or "delivery" in reason:
        dispute_type = "not_received"
    elif "duplicate" in reason:
        dispute_type = "duplicate"
    elif "quality" in reason or "defective" in reason:
        dispute_type = "quality_issue"
    
    # Create dispute record
    amount = payment.amount
    
    dispute = Dispute(
        razorpay_dispute_id=razorpay_dispute_id,
        payment_id=payment.id,
        customer_id=payment.customer_id,
        dispute_type=dispute_type,
        amount=amount,
        status="open"
    )
    
    db.add(dispute)
    db.commit()
    db.refresh(dispute)
    
    return {
        "success": True,
        "message": f"Dispute created: {dispute.id}",
        "dispute_id": dispute.id,
        "dispute_type": dispute_type
    }


async def handle_dispute_resolved(payment_data: dict, db: Session):
    """Handle dispute resolved event."""
    dispute_data = payment_data.get("dispute", {}).get("entity", {})
    razorpay_dispute_id = dispute_data.get("id")
    resolution = dispute_data.get("resolution", "")
    
    # Find dispute
    dispute = db.query(Dispute).filter(
        Dispute.razorpay_dispute_id == razorpay_dispute_id
    ).first()
    
    if dispute:
        # Determine outcome
        if "won" in resolution.lower() or "favor" in resolution.lower():
            dispute.status = "won"
        elif "lost" in resolution.lower() or "against" in resolution.lower():
            dispute.status = "lost"
        else:
            dispute.status = "escalated"
        
        dispute.resolved_at = datetime.utcnow()
        dispute.updated_at = datetime.utcnow()
        dispute.ai_evidence_summary = (dispute.ai_evidence_summary or "") + \
            f"\n\nResolution: {resolution}"
        
        db.commit()
        
        return {
            "success": True,
            "message": f"Dispute {dispute.id} resolved as {dispute.status}",
            "dispute_id": dispute.id,
            "status": dispute.status
        }
    
    return {"success": False, "message": "Dispute not found"}


@router.get("/razorpay/test")
def test_webhook_endpoint():
    """Test endpoint to verify webhook receiver is working."""
    return {
        "success": True,
        "message": "Webhook endpoint is active and receiving requests",
        "timestamp": datetime.utcnow().isoformat()
    }