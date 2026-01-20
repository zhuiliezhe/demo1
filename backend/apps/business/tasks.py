from celery import shared_task
from django.utils import timezone
from .models import Bill, DunningRecord


@shared_task
def daily_bill_automation():
    """
    每日账单自动化任务（建议每天早8点执行）
    按顺序执行：
    1. 自动生成下期账单
    2. 发送缴费通知
    3. 发送违约告知
    4. 发送违约金通知
    """
    from .services import (
        auto_generate_next_bills,
        check_and_send_payment_notices,
        check_and_send_breach_notices,
        check_and_send_penalty_notices
    )
    
    results = []
    
    # 1. 自动生成下期账单
    result = auto_generate_next_bills()
    results.append(f"[1] {result}")
    
    # 2. 发送缴费通知
    result = check_and_send_payment_notices()
    results.append(f"[2] {result}")
    
    # 3. 发送违约告知
    result = check_and_send_breach_notices()
    results.append(f"[3] {result}")
    
    # 4. 发送违约金通知
    result = check_and_send_penalty_notices()
    results.append(f"[4] {result}")
    
    return " | ".join(results)


@shared_task
def check_overdue_bills():
    """
    [已废弃 - 由 daily_bill_automation 替代]
    Daily check for overdue bills.
    Transition: pending_pay -> overdue
    """
    admin_now = timezone.now().date()
    overdue_bills = Bill.objects.filter(
        status='pending_pay',
        deadline_date__lt=admin_now
    )
    
    count = overdue_bills.update(status='overdue')
    return f"Updated {count} bills to overdue status."


@shared_task
def calculate_daily_penalties():
    """
    [已废弃 - 使用 services.calculate_penalty_amount 替代]
    Daily calculation of penalties for overdue bills.
    """
    from .services import calculate_penalty_amount
    
    # 获取所有需要计算违约金的账单
    penalty_bills = Bill.objects.filter(
        status__in=['breach_notified', 'penalty_notified'],
        breach_sent_at__isnull=False
    )
    
    updated_count = 0
    for bill in penalty_bills:
        penalty = calculate_penalty_amount(bill)
        if penalty > 0:
            print(f"Bill {bill.id}: Penalty Amount: {penalty}")
            updated_count += 1
        
    return f"Calculated penalties for {updated_count} bills."
