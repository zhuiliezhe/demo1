import os
import django
from datetime import date, timedelta
from decimal import Decimal

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from apps.business.models import Bill, Customer, PaymentRecord
from apps.business.services import calculate_penalty
from django.utils import timezone

def test_penalty_logic():
    print("Testing Strict Penalty Logic...")
    
    # 1. Mock Data Setup
    # We don't save to DB to avoid pollution, or we do and deleting?
    # calculate_penalty needs DB relations for PaymentRecord objects.filter(bill=bill).
    # So we must create valid objects.
    
    # Create Customer
    customer = Customer.objects.create(
        name="TestPenaltyUser",
        penalty_rate=0.001, # 0.1%
        status='active'
    )
    
    breach_date = timezone.now() - timedelta(days=10) # 10 days ago
    start_date = breach_date - timedelta(days=30)
    end_date = breach_date - timedelta(days=1)
    
    # Create Bill (10,000 Total)
    bill = Bill.objects.create(
        customer=customer,
        bill_type='rent',
        period_start=start_date.date(),
        period_end=end_date.date(),
        deadline_date=end_date.date(),
        amount_total=10000,
        amount_paid=5000, # Final state is 5000 paid
        status='penalty_notified',
        breach_sent_at=breach_date, # T-10
        penalty_sent_at=timezone.now()
    )
    
    # Add Payment Record (5,000 on T-5)
    payment_date = (breach_date + timedelta(days=5)).date()
    PaymentRecord.objects.create(
        bill=bill,
        payment_date=payment_date, # T-5
        amount=5000,
        payment_type='partial'
    )
    
    # 2. Run Calculation
    # Logic Expectation:
    # Period 1: Breach(T-10) to Payment(T-5). 5 Days. Balance 10,000.
    # Penalty 1 = 10000 * 0.001 * 5 = 50.
    # Period 2: Payment(T-5) to Now(T0). 5 Days. Balance 5,000.
    # Penalty 2 = 5000 * 0.001 * 5 = 25.
    # Total = 75.00
    
    penalty = calculate_penalty(bill)
    print(f"Calculated Penalty: {penalty}")
    
    expected = 75.00
    if abs(penalty - expected) < 0.01:
        print("SUCCESS: Penalty matches expected strict calculation.")
    else:
        print(f"FAILURE: Expected {expected}, got {penalty}")

    # Cleanup
    bill.delete()
    customer.delete()

if __name__ == '__main__':
    test_penalty_logic()
