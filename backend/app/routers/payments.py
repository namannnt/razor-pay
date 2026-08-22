from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Payment, Customer, RecoveryAction
from app.schemas import PaymentResponse, PaginatedResponse, RecoveryRecommendation
from app.services.payment_service import PaymentService
from app.services.recovery_service import RecoveryService

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.get("", response_model=PaginatedResponse)
def list_payments(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    failure_reason: Optional[str] = None,
    payment_method: Optional[str] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """
    List all payments with optional filters.
    """
    query = db.query(Payment)
    
    if status:
        query = query.filter(Payment.status == status)
    
    if failure_reason:
        query = query.filter(Payment.failure_reason == failure_reason)
    
    if payment_method:
        query = query.filter(Payment.payment_method == payment_method)
    
    if customer_id:
        query = query.filter(Payment.customer_id == customer_id)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    payments = query.order_by(Payment.created_at.desc()).offset(offset).limit(page_size).all()
    
    return PaginatedResponse(
        success=True,
        data=[PaymentResponse.model_validate(p) for p in payments],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    """
    Get a specific payment by ID.
    """
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    return PaymentResponse.model_validate(payment)


@router.post("/{payment_id}/recover")
def recover_payment(
    payment_id: int,
    action_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Execute recovery action for a failed payment.
    
    The system will:
    1. Classify the failure reason
    2. Check policy constraints (retry limits, quiet hours)
    3. Recommend and execute appropriate recovery action
    """
    recovery_service = RecoveryService(db)
    
    # First classify and get recommendation
    recommendation = recovery_service.classify_and_recommend(payment_id)
    if not recommendation:
        raise HTTPException(status_code=404, detail="Payment not found or cannot be recovered")
    
    # Execute recovery
    result = recovery_service.execute_recovery(payment_id, action_type)
    
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Recovery failed"))
    
    return {
        "success": True,
        "message": result.get("message"),
        "recommendation": recommendation,
        "action_id": result.get("action_id"),
        "scheduled": result.get("scheduled", False)
    }


@router.get("/{payment_id}/recommendation", response_model=RecoveryRecommendation)
def get_recovery_recommendation(payment_id: int, db: Session = Depends(get_db)):
    """
    Get AI-powered recovery recommendation for a payment.
    """
    recovery_service = RecoveryService(db)
    recommendation = recovery_service.classify_and_recommend(payment_id)
    
    if not recommendation:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    return RecoveryRecommendation(**recommendation)


@router.get("/{payment_id}/history")
def get_recovery_history(payment_id: int, db: Session = Depends(get_db)):
    """
    Get recovery action history for a payment.
    """
    recovery_service = RecoveryService(db)
    history = recovery_service.get_recovery_history(payment_id)
    
    return {
        "success": True,
        "payment_id": payment_id,
        "history": history
    }