from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta, date
from apps.settings.models import Project, Building, Template
from apps.business.models import Customer, Bill
from apps.business.tasks import check_overdue_bills, calculate_daily_penalties
from apps.business.services import generate_bill_document
from django.core.files.base import ContentFile
import os
from docx import Document

class Command(BaseCommand):
    help = 'Simulate the full business flow'

    def handle(self, *args, **options):
        self.stdout.write(">>> Starting Simulation...")

        # 1. Setup Basic Data
        self.stdout.write("1. Creating Reference Data...")
        project, _ = Project.objects.get_or_create(
            code="P001", 
            defaults={
                "name": "Demo Plaza", 
                "payee_name": "Demo Corp", 
                "payee_account": "123456789", 
                "bank_name": "ICBC"
            }
        )
        building, _ = Building.objects.get_or_create(project=project, code="B1", defaults={"name": "Building A"})
        
        # Create a dummy template file
        if not Template.objects.filter(type=1).exists():
            doc = Document()
            doc.add_paragraph("Rent Notice for {{ customer_name }}")
            doc.add_paragraph("Amount: {{ amount_cn }}")
            doc_path = "templates/rent_notice.docx"
            # Ensure dir exists
            os.makedirs(os.path.join('media', 'templates'), exist_ok=True)
            doc.save(os.path.join('media', doc_path))
            
            Template.objects.create(type=1, file_path=doc_path, is_active=True)
            self.stdout.write("   Created dummy template.")

        # 2. Create Customer
        self.stdout.write("2. Creating Customer...")
        customer, _ = Customer.objects.get_or_create(
            name="Tech Startups Inc.",
            project=project,
            building=building,
            defaults={
                "contact_person": "John Doe",
                "phone": "13800138000",
                "room_number": "101",
                "area": 100,
                "contract_start": date(2024, 1, 1),
                "contract_end": date(2025, 12, 31),
                "monthly_rent": 50000,
                "monthly_property_fee": 5000,
                "penalty_rate": 0.001
            }
        )

        # 3. Generate Bill (Simulate Logic)
        self.stdout.write("3. Generating Bill...")
        bill, created = Bill.objects.get_or_create(
            customer=customer,
            period_start=date(2024, 6, 1),
            period_end=date(2024, 6, 30),
            bill_type='rent',
            defaults={
                "deadline_date": date(2024, 5, 25), # Past date to simulate overdue
                "amount_total": 50000,
                "status": "pending_pay"
            }
        )
        if created:
            self.stdout.write(f"   Created Bill #{bill.id} for 50,000 RMB")

        # 4. Generate Document
        self.stdout.write("4. Testing Document Generation...")
        try:
            path = generate_bill_document(bill, 1) # 1 = Rent Notice
            self.stdout.write(f"   Success! Generated at: {path}")
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"   Failed: {e}"))

        # 5. Run Celery Tasks (Synchronously)
        self.stdout.write("5. Running Celery Tasks (Overdue Check)...")
        # Bill deadline is 2024-05-25, today is likely later (simulated).
        # We need to ensure the system thinks "today" is after deadline.
        # Since we use timezone.now() in tasks, valid real-time testing works if bill date is old.
        
        res_overdue = check_overdue_bills()
        self.stdout.write(f"   Check Result: {res_overdue}")
        
        bill.refresh_from_db()
        self.stdout.write(f"   Bill Status is now: {bill.status}")

        if bill.status == 'overdue':
             self.stdout.write("6. Calculating Penalties...")
             res_penalty = calculate_daily_penalties()
             self.stdout.write(f"   Penalty Result: {res_penalty}")

        self.stdout.write(self.style.SUCCESS(">>> Simulation Complete"))
