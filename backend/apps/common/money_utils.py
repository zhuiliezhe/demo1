import warnings
from decimal import Decimal

def amount_to_cn(amount):
    """
    Convert amount to Chinese uppercase.
    Simple implementation suitable for demo. 
    For production, consider using a robust library like `cn2an`.
    """
    if not isinstance(amount, (int, float, Decimal)):
        return str(amount)
        
    amount = Decimal(str(amount)).quantize(Decimal('0.01'))
    
    CN_NUM = {
        '0': '零', '1': '壹', '2': '贰', '3': '叁', '4': '肆', 
        '5': '伍', '6': '陆', '7': '柒', '8': '捌', '9': '玖'
    }
    CN_UNIT = {
        0: '分', 1: '角', 2: '元', 3: '拾', 4: '佰', 5: '仟', 
        6: '万', 7: '拾', 8: '佰', 9: '仟', 10: '亿'
    }
    
    s_amount = str(int(amount * 100))
    s_len = len(s_amount)
    
    result = ''
    for i, char in enumerate(s_amount):
        num = int(char)
        unit_idx = s_len - 1 - i
        
        # Simple logic: append num + unit
        # Needs more complex logic for handling multiple zeros, but this is a start
        result += CN_NUM[char] + CN_UNIT.get(unit_idx, '')
        
    return result
