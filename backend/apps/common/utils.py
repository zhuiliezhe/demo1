import datetime
from datetime import timedelta
from chinese_calendar import is_workday

def calculate_target_date(base_date, offset_days, is_workday_mode=False):
    """
    Calculate target date.
    :param base_date: datetime.date object
    :param offset_days: int (positive or negative)
    :param is_workday_mode: bool, if True only count workdays
    :return: datetime.date
    """
    if offset_days == 0:
        return base_date

    current_date = base_date
    direction = 1 if offset_days > 0 else -1
    remaining = abs(offset_days)
    
    while remaining > 0:
        current_date += timedelta(days=direction)
        if is_workday_mode:
            if is_workday(current_date):
                remaining -= 1
        else:
            remaining -= 1
            
    return current_date
