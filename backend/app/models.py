# Re-export models from database.py for backward compatibility
from app.database import Customer, Payment, RecoveryAction, Dispute, Base

__all__ = ["Customer", "Payment", "RecoveryAction", "Dispute", "Base"]