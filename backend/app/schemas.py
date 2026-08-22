from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# Customer Schemas
class CustomerBase(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Payment Schemas
class PaymentBase(BaseModel):
    amount: float
    currency: str = "INR"
    status: str = "pending"
    failure_reason: Optional[str] = None
    payment_method: Optional[str] = None
    metadata_json: Optional[str] = None


class PaymentCreate(PaymentBase):
    customer_id: int


class PaymentResponse(PaymentBase):
    id: int
    razorpay_payment_id: Optional[str] = None
    customer_id: int
    created_at: datetime
    updated_at: datetime
    customer: Optional[CustomerResponse] = None
    
    class Config:
        from_attributes = True


class PaymentFilter(BaseModel):
    status: Optional[str] = None
    failure_reason: Optional[str] = None
    payment_method: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


# Recovery Action Schemas
class RecoveryActionBase(BaseModel):
    action_type: str
    status: str = "pending"
    retry_count: int = 0
    result: Optional[str] = None


class RecoveryActionCreate(RecoveryActionBase):
    payment_id: int
    customer_id: int


class RecoveryActionResponse(RecoveryActionBase):
    id: int
    payment_id: int
    customer_id: int
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class RecoveryRecommendation(BaseModel):
    payment_id: int
    failure_reason: str
    recommended_action: str
    priority: str  # high, medium, low
    reason: str


# Dispute Schemas
class DisputeBase(BaseModel):
    dispute_type: str
    amount: float
    status: str = "open"


class DisputeCreate(DisputeBase):
    payment_id: int
    customer_id: int


class DisputeResponse(DisputeBase):
    id: int
    razorpay_dispute_id: Optional[str] = None
    payment_id: int
    customer_id: int
    evidence_generated: bool = False
    win_probability: Optional[float] = None
    ai_evidence_summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class EvidenceGenerationRequest(BaseModel):
    dispute_id: int


class EvidenceResponse(BaseModel):
    dispute_id: int
    evidence_summary: str
    win_probability: float
    recommended_actions: List[str]
    documents_needed: List[str]


# Dashboard Schemas
class DashboardStats(BaseModel):
    at_risk_amount: float
    failed_payments_count: int
    recovered_today: int
    recovered_amount_today: float
    open_disputes: int
    total_revenue_today: float
    recovery_rate: float


# Webhook Schemas
class RazorpayWebhookPayload(BaseModel):
    event: str
    payload: dict


# API Response wrappers
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


class PaginatedResponse(BaseModel):
    success: bool
    data: List
    total: int
    page: int
    page_size: int