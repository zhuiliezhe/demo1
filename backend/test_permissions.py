import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.business.models import Customer
User = get_user_model()

class SecurityTest(TestCase):
    def setUp(self):
        # Create Users
        self.admin = User.objects.create_user(username='test_admin', password='password', role='admin')
        self.staff = User.objects.create_user(username='test_staff', password='password', role='staff')
        
        self.client_admin = APIClient()
        token_admin = str(RefreshToken.for_user(self.admin).access_token)
        self.client_admin.credentials(HTTP_AUTHORIZATION=f'Bearer {token_admin}')
        
        self.client_staff = APIClient()
        token_staff = str(RefreshToken.for_user(self.staff).access_token)
        self.client_staff.credentials(HTTP_AUTHORIZATION=f'Bearer {token_staff}')

    def test_customer_creation_status(self):
        """Test that Staff created customers are Pending, Admin are Active"""
        print("\n[Test 1] Customer Creation Workflow")
        
        # Staff creates
        resp = self.client_staff.post('/api/business/customers/', {
            'name': 'Staff Created Corp',
            'contact_person': 'Mr. Staff',
            'phone': '123',
            'customer_type': 'company',
            'advance_notice_days': 30
        }, format='json')
        
        if resp.status_code == 201:
            c_staff = Customer.objects.get(name='Staff Created Corp')
            print(f"  Staff Created Customer Status: {c_staff.status}")
            if c_staff.status == 'pending':
                print("  SUCCESS: Staff creation defaults to Pending.")
            else:
                print(f"  FAILURE: Expected 'pending', got '{c_staff.status}'")
        else:
            print(f"  FAILURE: Creation failed {resp.content}")

        # Admin creates
        resp = self.client_admin.post('/api/business/customers/', {
            'name': 'Admin Created Corp',
            'contact_person': 'Mr. Admin',
            'phone': '456',
            'customer_type': 'company',
            'advance_notice_days': 30
        }, format='json')
        
        if resp.status_code == 201:
            c_admin = Customer.objects.get(name='Admin Created Corp')
            print(f"  Admin Created Customer Status: {c_admin.status}")
            if c_admin.status == 'active':
                 print("  SUCCESS: Admin creation defaults to Active.")
            else:
                 print(f"  FAILURE: Expected 'active', got '{c_admin.status}'")
        else:
            print(f"  FAILURE: Admin Creation failed {resp.content}")

    def test_approval_permission(self):
        """Test that Staff cannot approve, Admin can"""
        print("\n[Test 2] Approval Permission")
        
        # Create a pending customer (using create method to bypass view logic)
        c = Customer.objects.create(name='Pending Corp', status='pending')
        
        # Staff tries to approve
        url = f'/api/business/customers/{c.id}/approve/'
        resp = self.client_staff.post(url)
        print(f"  Staff Approve Response: {resp.status_code}")
        
        if resp.status_code == 403:
            print("  SUCCESS: Staff denied approval rights.")
        else:
             print(f"  FAILURE: Staff allowed to approve? Code {resp.status_code}")
             
        # Admin tries to approve
        resp = self.client_admin.post(url)
        c.refresh_from_db()
        print(f"  Admin Approve Response: {resp.status_code}, New Status: {c.status}")
        
        if resp.status_code == 200 and c.status == 'active':
            print("  SUCCESS: Admin approved successfully.")
        else:
            print("  FAILURE: Admin approval failed.")

if __name__ == '__main__':
    from django.core.management import call_command
    import unittest
    unittest.main()
