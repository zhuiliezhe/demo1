import os
import django
from datetime import timedelta
from decimal import Decimal
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from apps.business.models import Customer, Bill, PaymentRecord
from django.utils import timezone

def populate():
    print("========== Populating Test Data ==========")
    
    # Clean previous test data (Identified by specific prefix or marking? We'll just delete by name for safety)
    Customer.objects.filter(name__startswith="[Test]").delete()
    print("Cleaned old test data.")

    # 1. Customer A: The Model Citizen (Paid)
    c1 = Customer.objects.create(
        name="[Test] 守约企业有限公司",
        contact_person="李守约",
        phone="13800138000",
        status='active',
        contract_start=timezone.now().date() - timedelta(days=90),
        contract_end=timezone.now().date() + timedelta(days=275),
        monthly_rent=10000,
        monthly_property_fee=1000,
        advance_notice_days=15       
    )
    
    # Create a PAId Bill
    period_start = timezone.now().date() - timedelta(days=60)
    period_end = period_start + timedelta(days=30)
    b1 = Bill.objects.create(
        customer=c1,
        bill_type='rent',
        period_start=period_start,
        period_end=period_end,
        deadline_date=period_start,
        amount_total=10000,
        amount_paid=10000,
        status='paid',
        payment_date=period_start + timedelta(days=2) # Paid on time
    )
    PaymentRecord.objects.create(
        bill=b1,
        payment_date=period_start + timedelta(days=2),
        amount=10000,
        payment_type='full',
        remark="自动转账"
    )
    print(f"Created Customer A: {c1.name} with Paid Bill.")

    # 2. Customer B: The Defaulter (Strict Penalty Showcase)
    c2 = Customer.objects.create(
        name="[Test] 困难户个体店",
        contact_person="张违约",
        phone="13900139000",
        status='active',
        contract_start=timezone.now().date() - timedelta(days=120),
        contract_end=timezone.now().date() + timedelta(days=245),
        monthly_rent=5000,
        monthly_property_fee=500,
        advance_notice_days=7,
        penalty_rate=0.001 # 0.1% / day
    )
    
    # Create an OVERDUE/PENALTY Bill
    # Timeline:
    # Breach Notice Sent: T-10
    # Bill Start: T-40
    # Deadline: T-40
    # Partial Payment: T-5 (Paid half)
    breach_date = timezone.now() - timedelta(days=10)
    bill_start = breach_date - timedelta(days=30)
    
    b2 = Bill.objects.create(
        customer=c2,
        bill_type='rent',
        period_start=bill_start.date(),
        period_end=bill_start.date() + timedelta(days=30),
        deadline_date=bill_start.date(),
        amount_total=5000,
        amount_paid=2500, # Paid half
        status='penalty_notified', # Fully in penalty mode
        breach_sent_at=breach_date,
        penalty_sent_at=breach_date + timedelta(days=7) # Sent 3 days ago (T-3)
    )
    
    # Record the partial payment (T-5)
    # This proves strict logic: Penalty for Day -10 to -5 is on 5000. Day -5 to 0 is on 2500.
    PaymentRecord.objects.create(
        bill=b2,
        payment_date=(breach_date + timedelta(days=5)).date(),
        amount=2500,
        payment_type='partial',
        remark="资金周转困难，先付一半"
    )
    print(f"Created Customer B: {c2.name} with Penalty Bill (Partial Paid).")

    # 3. Customer C: The Applicant (Pending)
    c3 = Customer.objects.create(
        name="[Test] 新梦想创业公司",
        contact_person="王梦想",
        phone="13700137000",
        status='pending', # Needs Approval
        contract_start=timezone.now().date() + timedelta(days=10),
        contract_end=timezone.now().date() + timedelta(days=375),
        monthly_rent=8000,
        monthly_property_fee=800,
        advance_notice_days=30
    )
    print(f"Created Customer C: {c3.name} (Pending Approval).")
    
    print("========== Population Complete ==========")

if __name__ == '__main__':
    populate()
