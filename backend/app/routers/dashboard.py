from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict, Any

from app.database import get_db
from app.models import Payment, RecoveryAction, Dispute, Customer
from app.schemas import DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """
    Get dashboard statistics for revenue recovery overview.
    
    Returns:
    - at_risk_amount: Total amount from failed payments
    - failed_payments_count: Number of failed payments
    - recovered_today: Number of payments recovered today
    - recovered_amount_today: Amount recovered today
    - open_disputes: Number of open disputes
    - total_revenue_today: Total successful revenue today
    - recovery_rate: Percentage of recovered vs failed
    """
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Calculate at-risk amount (failed payments)
    failed_payments = db.query(Payment).filter(Payment.status == "failed").all()
    at_risk_amount = sum(p.amount for p in failed_payments)
    failed_payments_count = len(failed_payments)
    
    # Count recovered today (payments that were failed but now captured)
    # For simplicity, count successful recovery actions today
    recovered_today = db.query(RecoveryAction).filter(
        RecoveryAction.status == "completed",
        RecoveryAction.created_at >= today_start
    ).count()
    
    # Calculate recovered amount (sum of amounts for payments with completed recovery actions today)
    recovered_payment_ids = db.query(RecoveryAction.payment_id).filter(
        RecoveryAction.status == "completed",
        RecoveryAction.created_at >= today_start
    ).all()
    recovered_amount_today = 0.0
    for (pid,) in recovered_payment_ids:
        payment = db.query(Payment).filter(Payment.id == pid).first()
        if payment:
            recovered_amount_today += payment.amount
    
    # Count open disputes
    open_disputes = db.query(Dispute).filter(Dispute.status == "open").count()
    
    # Calculate total revenue today (captured payments)
    total_revenue_today = db.query(Payment).filter(
        Payment.status == "captured",
        Payment.created_at >= today_start
    ).all()
    total_revenue_amount = sum(p.amount for p in total_revenue_today)
    
    # Calculate recovery rate
    total_failed = db.query(Payment).filter(Payment.status == "failed").count()
    total_recovered_all_time = db.query(RecoveryAction).filter(
        RecoveryAction.status == "completed"
    ).count()
    
    recovery_rate = 0.0
    if total_failed > 0:
        recovery_rate = (total_recovered_all_time / total_failed) * 100
    
    return DashboardStats(
        at_risk_amount=at_risk_amount,
        failed_payments_count=failed_payments_count,
        recovered_today=recovered_today,
        recovered_amount_today=recovered_amount_today,
        open_disputes=open_disputes,
        total_revenue_today=total_revenue_amount,
        recovery_rate=round(recovery_rate, 2)
    )


@router.get("/breakdown")
def get_revenue_breakdown(db: Session = Depends(get_db)):
    """
    Get revenue breakdown by payment method and failure reason.
    """
    # By payment method
    payment_methods = db.query(
        Payment.payment_method,
        Payment.status
    ).all()
    
    method_stats = {}
    for method, status in payment_methods:
        method = method or "unknown"
        if method not in method_stats:
            method_stats[method] = {"success": 0, "failed": 0, "pending": 0}
        if status == "captured":
            method_stats[method]["success"] += 1
        elif status == "failed":
            method_stats[method]["failed"] += 1
        else:
            method_stats[method]["pending"] += 1
    
    # By failure reason
    failure_reasons = db.query(
        Payment.failure_reason,
        Payment.amount
    ).filter(Payment.status == "failed").all()
    
    reason_stats = {}
    for reason, amount in failure_reasons:
        reason = reason or "unknown"
        if reason not in reason_stats:
            reason_stats[reason] = {"count": 0, "amount": 0.0}
        reason_stats[reason]["count"] += 1
        reason_stats[reason]["amount"] += amount
    
    return {
        "success": True,
        "by_payment_method": method_stats,
        "by_failure_reason": reason_stats
    }


@router.get("/trend")
def get_recovery_trend(days: int = 7, db: Session = Depends(get_db)):
    """
    Get recovery trend for the last N days.
    """
    now = datetime.utcnow()
    trend_data = []
    
    for i in range(days):
        day_start = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        # Count recoveries for this day
        recoveries = db.query(RecoveryAction).filter(
            RecoveryAction.status == "completed",
            RecoveryAction.created_at >= day_start,
            RecoveryAction.created_at < day_end
        ).count()
        
        # Count failures for this day
        failures = db.query(Payment).filter(
            Payment.status == "failed",
            Payment.created_at >= day_start,
            Payment.created_at < day_end
        ).count()
        
        trend_data.append({
            "date": day_start.strftime("%Y-%m-%d"),
            "recoveries": recoveries,
            "failures": failures
        })
    
    return {
        "success": True,
        "days": days,
        "data": list(reversed(trend_data))  # Oldest first
    }