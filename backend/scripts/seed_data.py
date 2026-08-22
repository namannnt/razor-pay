#!/usr/bin/env python3
"""
Seed script to generate synthetic data for ReviveAI platform.
Creates 20 customers, 50 payments with 75% failures, and 2 disputes.
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Customer, Payment, RecoveryAction, Dispute

# Sample data
FIRST_NAMES = ["Rajesh", "Priya", "Amit", "Sneha", "Vikram", "Ananya", "Rahul", "Deepika", 
               "Arjun", "Kavya", "Sanjay", "Meera", "Karan", "Pooja", "Rohan", "Neha",
               "Aditya", "Ritu", "Manish", "Simran", "Suresh", "Lata", "Dinesh", "Usha"]

LAST_NAMES = ["Sharma", "Verma", "Gupta", "Singh", "Patel", "Kumar", "Reddy", "Desai",
              "Joshi", "Mehta", "Malhotra", "Iyer", "Nair", "Pillai", "Menon", "Das",
              "Sen", "Roy", "Banerjee", "Chatterjee", "Mukherjee", "Bose", "Ghosh"]

CITIES = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Pune", "Ahmedabad", 
          "Kolkata", "Jaipur", "Lucknow"]

FAILURE_REASONS = [
    "upi_timeout",
    "card_expired", 
    "insufficient_funds",
    "fraud_suspected",
    "card_declined",
    "invalid_details",
    "network_error"
]

PAYMENT_METHODS = ["card", "upi", "netbanking", "wallet"]

DISPUTE_TYPES = ["fraudulent", "not_received", "duplicate", "quality_issue"]


def create_customers(db, count=20):
    """Create synthetic customers."""
    customers = []
    
    for i in range(count):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        name = f"{first_name} {last_name}"
        
        # Generate unique email
        email = f"{first_name.lower()}.{last_name.lower()}{i}@example.com"
        
        # Generate phone number
        phone = f"+91{random.randint(7000000000, 9999999999)}"
        
        customer = Customer(
            name=name,
            email=email,
            phone=phone,
            created_at=datetime.utcnow() - timedelta(days=random.randint(1, 90))
        )
        
        db.add(customer)
        customers.append(customer)
    
    db.commit()
    print(f"✓ Created {count} customers")
    return customers


def create_payments(db, customers, count=50, failure_rate=0.75):
    """Create synthetic payments with specified failure rate."""
    payments = []
    
    for i in range(count):
        customer = random.choice(customers)
        
        # Determine if this payment should fail
        is_failed = random.random() < failure_rate
        
        # Generate amount (₹500 to ₹50,000)
        amount = round(random.uniform(500, 50000), 2)
        
        # Select payment method
        payment_method = random.choice(PAYMENT_METHODS)
        
        # Set status and failure reason
        if is_failed:
            status = "failed"
            failure_reason = random.choice(FAILURE_REASONS)
            
            # Weight certain failure reasons more heavily
            if random.random() < 0.3:
                failure_reason = "upi_timeout"  # Most common
            elif random.random() < 0.2:
                failure_reason = "insufficient_funds"
        else:
            status = "captured"
            failure_reason = None
        
        # Create payment
        payment = Payment(
            razorpay_payment_id=f"pay_{random.randint(100000, 999999)}" if not is_failed else None,
            customer_id=customer.id,
            amount=amount,
            currency="INR",
            status=status,
            failure_reason=failure_reason,
            payment_method=payment_method,
            created_at=datetime.utcnow() - timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23)
            ),
            metadata_json=f'{{"order_id": "ORD{i:04d}", "source": "web"}}'
        )
        
        db.add(payment)
        payments.append(payment)
    
    db.commit()
    print(f"✓ Created {count} payments ({sum(1 for p in payments if p.status == 'failed')} failed)")
    return payments


def create_recovery_actions(db, payments, customers):
    """Create some recovery actions for failed payments."""
    failed_payments = [p for p in payments if p.status == "failed"]
    
    actions_created = 0
    
    # Create recovery actions for ~40% of failed payments
    for payment in random.sample(failed_payments, min(int(len(failed_payments) * 0.4), len(failed_payments))):
        action_type = random.choice(["payment_link", "email_retry", "whatsapp_message"])
        
        recovery_action = RecoveryAction(
            payment_id=payment.id,
            customer_id=payment.customer_id,
            action_type=action_type,
            status=random.choice(["completed", "sent", "pending"]),
            retry_count=random.randint(0, 2),
            scheduled_at=datetime.utcnow() - timedelta(hours=random.randint(1, 48)) if random.random() < 0.5 else None,
            sent_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)),
            result=f"Recovery attempt via {action_type}"
        )
        
        db.add(recovery_action)
        actions_created += 1
    
    db.commit()
    print(f"✓ Created {actions_created} recovery actions")
    return actions_created


def create_disputes(db, payments, customers, count=2):
    """Create synthetic disputes."""
    disputes = []
    
    # Select random failed payments for disputes
    failed_payments = [p for p in payments if p.status == "failed"]
    dispute_payments = random.sample(failed_payments, min(count, len(failed_payments)))
    
    for payment in dispute_payments:
        customer = next(c for c in customers if c.id == payment.customer_id)
        
        dispute = Dispute(
            razorpay_dispute_id=f"dsp_{random.randint(100000, 999999)}",
            payment_id=payment.id,
            customer_id=customer.id,
            dispute_type=random.choice(DISPUTE_TYPES),
            amount=payment.amount,
            status="open",
            evidence_generated=False,
            win_probability=None,
            created_at=datetime.utcnow() - timedelta(days=random.randint(1, 14))
        )
        
        db.add(dispute)
        disputes.append(dispute)
    
    db.commit()
    print(f"✓ Created {count} disputes")
    return disputes


def main():
    """Main seed function."""
    print("=" * 50)
    print("ReviveAI - Database Seed Script")
    print("=" * 50)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Clear existing data (optional)
        db.query(Dispute).delete()
        db.query(RecoveryAction).delete()
        db.query(Payment).delete()
        db.query(Customer).delete()
        db.commit()
        print("✓ Cleared existing data")
        
        # Create customers
        customers = create_customers(db, count=20)
        
        # Create payments (75% failure rate)
        payments = create_payments(db, customers, count=50, failure_rate=0.75)
        
        # Create recovery actions
        create_recovery_actions(db, payments, customers)
        
        # Create disputes
        create_disputes(db, payments, customers, count=2)
        
        # Print summary
        print("\n" + "=" * 50)
        print("SEED SUMMARY")
        print("=" * 50)
        
        total_customers = db.query(Customer).count()
        total_payments = db.query(Payment).count()
        failed_payments = db.query(Payment).filter(Payment.status == "failed").count()
        captured_payments = db.query(Payment).filter(Payment.status == "captured").count()
        total_recovery_actions = db.query(RecoveryAction).count()
        total_disputes = db.query(Dispute).count()
        at_risk_amount = db.query(Payment).filter(
            Payment.status == "failed"
        ).with_entities(Payment.amount).all()
        at_risk_total = sum(a[0] for a in at_risk_amount)
        
        print(f"Customers:           {total_customers}")
        print(f"Total Payments:      {total_payments}")
        print(f"  - Captured:        {captured_payments}")
        print(f"  - Failed:          {failed_payments}")
        print(f"Recovery Actions:    {total_recovery_actions}")
        print(f"Disputes:            {total_disputes}")
        print(f"At-Risk Amount:      ₹{at_risk_total:,.2f}")
        print("=" * 50)
        print("\n✓ Seed completed successfully!")
        print("\nRun the API with: cd backend && uvicorn app.main:app --reload")
        print("View docs at: http://localhost:8000/docs\n")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()