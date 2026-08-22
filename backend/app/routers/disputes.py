from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime

from app.database import get_db
from app.models import Dispute, Payment, Customer
from app.schemas import DisputeResponse, EvidenceResponse

router = APIRouter(prefix="/api/disputes", tags=["disputes"])


@router.get("", response_model=List[DisputeResponse])
def list_disputes(
    status: str = None,
    db: Session = Depends(get_db)
):
    """
    List all disputes with optional status filter.
    """
    query = db.query(Dispute)
    
    if status:
        query = query.filter(Dispute.status == status)
    
    disputes = query.order_by(Dispute.created_at.desc()).all()
    
    return [DisputeResponse.model_validate(d) for d in disputes]


@router.get("/{dispute_id}", response_model=DisputeResponse)
def get_dispute(dispute_id: int, db: Session = Depends(get_db)):
    """
    Get a specific dispute by ID.
    """
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found")
    
    return DisputeResponse.model_validate(dispute)


@router.post("/{dispute_id}/generate-evidence", response_model=EvidenceResponse)
def generate_evidence(dispute_id: int, db: Session = Depends(get_db)):
    """
    Generate AI-powered evidence for a dispute.
    
    Analyzes the payment history, customer behavior, and transaction details
    to create compelling evidence with win probability estimation.
    """
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found")
    
    # Get associated payment
    payment = db.query(Payment).filter(Payment.id == dispute.payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found for dispute")
    
    # Get customer
    customer = db.query(Customer).filter(Customer.id == payment.customer_id).first()
    
    # Generate AI-powered evidence (simulated)
    evidence_summary, win_probability, recommended_actions, documents_needed = \
        _generate_ai_evidence(dispute, payment, customer)
    
    # Update dispute record
    dispute.evidence_generated = True
    dispute.win_probability = win_probability
    dispute.ai_evidence_summary = evidence_summary
    dispute.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(dispute)
    
    return EvidenceResponse(
        dispute_id=dispute_id,
        evidence_summary=evidence_summary,
        win_probability=win_probability,
        recommended_actions=recommended_actions,
        documents_needed=documents_needed
    )


def _generate_ai_evidence(dispute: Dispute, payment: Payment, customer: Customer) -> tuple:
    """
    Generate AI-powered evidence based on dispute type and payment details.
    Returns: (evidence_summary, win_probability, recommended_actions, documents_needed)
    """
    
    # Base evidence templates by dispute type
    evidence_templates = {
        "fraudulent": {
            "base_probability": 0.65,
            "summary_template": "Transaction analysis shows {customer_history}. Payment was initiated from {device_info}. Customer has {account_age} account with {previous_transactions} previous successful transactions.",
            "actions": [
                "Submit IP address and device fingerprint logs",
                "Provide 3D Secure authentication proof",
                "Share transaction timing analysis",
                "Include customer's previous purchase history"
            ],
            "documents": [
                "Transaction log with timestamp",
                "IP address and geolocation data",
                "Device fingerprint report",
                "3D Secure authentication receipt",
                "Customer purchase history"
            ]
        },
        "not_received": {
            "base_probability": 0.75,
            "summary_template": "Delivery confirmation shows package was delivered on {delivery_date}. Tracking number {tracking_id} confirms delivery to {address}. Customer signature was obtained.",
            "actions": [
                "Submit delivery confirmation with signature",
                "Provide tracking information",
                "Share shipping carrier confirmation",
                "Include product photos before shipping"
            ],
            "documents": [
                "Delivery confirmation receipt",
                "Tracking information screenshot",
                "Shipping carrier confirmation letter",
                "Product packaging photos",
                "Customer communication history"
            ]
        },
        "duplicate": {
            "base_probability": 0.80,
            "summary_template": "System logs confirm only one successful transaction. Second attempt failed with {failure_reason}. No duplicate charge was processed.",
            "actions": [
                "Submit transaction logs showing single charge",
                "Provide bank settlement records",
                "Share authorization vs capture details",
                "Include refund policy documentation"
            ],
            "documents": [
                "Transaction settlement report",
                "Bank statement showing single charge",
                "Authorization logs",
                "Payment gateway dashboard screenshot"
            ]
        },
        "quality_issue": {
            "base_probability": 0.55,
            "summary_template": "Product was delivered as described. Quality matches listing specifications. Customer received item on {delivery_date} with {warranty_period} warranty.",
            "actions": [
                "Submit product specification sheet",
                "Provide quality certification",
                "Share customer communication before dispute",
                "Include return/refund policy acknowledgment"
            ],
            "documents": [
                "Product specification document",
                "Quality certification",
                "Listing screenshots",
                "Customer order confirmation",
                "Terms of service acceptance"
            ]
        }
    }
    
    # Get template for dispute type
    template = evidence_templates.get(dispute.dispute_type, evidence_templates["fraudulent"])
    
    # Adjust probability based on amount (higher amounts may have lower win rate)
    amount_factor = 1.0
    if payment.amount > 50000:
        amount_factor = 0.9
    elif payment.amount < 1000:
        amount_factor = 1.1
    
    # Calculate win probability
    win_probability = min(0.95, max(0.15, template["base_probability"] * amount_factor))
    
    # Generate evidence summary
    evidence_summary = template["summary_template"].format(
        customer_history="a verified purchase history" if customer else "limited history",
        device_info="registered device",
        account_age="an established",
        previous_transactions="multiple",
        delivery_date=payment.created_at.strftime("%Y-%m-%d"),
        tracking_id=f"TRK{payment.id}XYZ",
        address="registered address",
        failure_reason="insufficient funds",
        warranty_period="1 year"
    )
    
    # Add AI-generated insights
    ai_insights = f"\n\nAI Analysis: Based on {len(template['actions'])} key factors, this dispute has a {win_probability*100:.0f}% chance of successful resolution. "
    
    if dispute.dispute_type == "fraudulent":
        ai_insights += "Recommend emphasizing authentication proofs and transaction legitimacy."
    elif dispute.dispute_type == "not_received":
        ai_insights += "Strong case - delivery confirmation is compelling evidence."
    elif dispute.dispute_type == "duplicate":
        ai_insights += "Very strong case - technical logs clearly show single transaction."
    else:
        ai_insights += "Consider offering partial refund as alternative resolution."
    
    evidence_summary += ai_insights
    
    return evidence_summary, round(win_probability, 2), template["actions"], template["documents"]


@router.get("/{dispute_id}/evidence")
def get_evidence(dispute_id: int, db: Session = Depends(get_db)):
    """
    Get generated evidence for a dispute.
    """
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found")
    
    if not dispute.evidence_generated:
        raise HTTPException(status_code=400, detail="Evidence not yet generated for this dispute")
    
    return {
        "success": True,
        "dispute_id": dispute_id,
        "evidence_summary": dispute.ai_evidence_summary,
        "win_probability": dispute.win_probability,
        "generated_at": dispute.updated_at.isoformat()
    }


@router.post("/{dispute_id}/submit")
def submit_dispute(dispute_id: int, db: Session = Depends(get_db)):
    """
    Mark dispute as submitted with evidence.
    """
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found")
    
    if not dispute.evidence_generated:
        raise HTTPException(status_code=400, detail="Generate evidence before submitting")
    
    dispute.status = "evidence_submitted"
    dispute.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(dispute)
    
    return {
        "success": True,
        "message": "Dispute submitted with evidence",
        "dispute_id": dispute_id,
        "status": dispute.status
    }


@router.post("/{dispute_id}/status")
def update_dispute_status(
    dispute_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """
    Update dispute status (won, lost, escalated).
    """
    valid_statuses = ["open", "evidence_submitted", "won", "lost", "escalated"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found")
    
    dispute.status = status
    if status in ["won", "lost"]:
        dispute.resolved_at = datetime.utcnow()
    
    dispute.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(dispute)
    
    return {
        "success": True,
        "message": f"Dispute status updated to {status}",
        "dispute_id": dispute_id,
        "status": status,
        "resolved_at": dispute.resolved_at.isoformat() if dispute.resolved_at else None
    }