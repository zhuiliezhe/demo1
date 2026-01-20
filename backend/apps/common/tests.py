from django.test import SimpleTestCase
from datetime import date
from .utils import calculate_target_date

class DateCalculationTest(SimpleTestCase):
    def test_basic_natural_days(self):
        # 2024-05-01 + 10 days = 2024-05-11
        base = date(2024, 5, 1)
        target = calculate_target_date(base, 10, is_workday_mode=False)
        self.assertEqual(target, date(2024, 5, 11))

    def test_reverse_natural_days(self):
        # 2024-05-11 - 10 days = 2024-05-01
        base = date(2024, 5, 11)
        target = calculate_target_date(base, -10, is_workday_mode=False)
        self.assertEqual(target, date(2024, 5, 1))

    def test_workdays_around_labor_day_2024(self):
        # 2024-04-30 is a workday (Tuesday)
        # May 1-5 are holidays
        # May 6 is a workday (Monday)
        
        base = date(2024, 4, 30)
        target = calculate_target_date(base, 1, is_workday_mode=True)
        # Should skip May 1,2,3,4,5
        self.assertEqual(target, date(2024, 5, 6))

    def test_reverse_workdays(self):
        # Go back 1 workday from May 6 -> April 30
        base = date(2024, 5, 6)
        target = calculate_target_date(base, -1, is_workday_mode=True)
        self.assertEqual(target, date(2024, 4, 30))
