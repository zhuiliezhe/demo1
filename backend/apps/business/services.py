from django.utils import timezone
from dateutil.relativedelta import relativedelta
from .models import Bill, Customer, DunningRecord
from apps.settings.models import Template
from django.conf import settings
import os
import io
import subprocess
import tempfile
import shutil

def number_to_rmb(num):
    """
    Convert a number to Chinese RMB capital format.
    """
    units = ['', '拾', '佰', '仟', '万', '拾', '佰', '仟', '亿']
    digits = ['零', '壹', '贰', '叁', '肆', '伍', '陆', '柒', '捌', '玖']
    
    if num == 0:
        return '零元整'
    
    try:
        # Simple integer part
        s = str(int(float(num)))
        result = ''
        for i, digit in enumerate(s[::-1]):
            if digit != '0':
                result = digits[int(digit)] + units[i] + result
            else:
                if not result.startswith('零'):
                    result = '零' + result
        
        result = result.rstrip('零') + '元整'
        return result
    except:
        return str(num)

def generate_bills_for_customer(customer):
    """
    Generate the first bill for a newly created customer.
    The logic ensures we create a bill from contract_start for the first period.
    """
    if not customer.contract_start or not customer.contract_end:
        return
        
    start_date = customer.contract_start
    # Calculate period length based on frequency
    # ('month', 'quarter', 'half_year', 'year')
    freq = customer.payment_frequency
    
    months = 1
    if freq == 'quarter':
        months = 3
    elif freq == 'half_year':
        months = 6
    elif freq == 'year':
        months = 12
        
    end_date = start_date + relativedelta(months=months) - relativedelta(days=1)
    
    # Cap at contract end
    if end_date > customer.contract_end:
        end_date = customer.contract_end
        
    # DEADLINE usually is start_date + 7 days or something, let's say 10 days
    deadline = start_date + relativedelta(days=10)
    
    # Check if bill exists
    existing = Bill.objects.filter(
        customer=customer,
        period_start=start_date,
        bill_type='rent' # Simplification: assume rent bill covers properties for now or split them
    ).exists()
    
    if existing:
        return

    # Calculate amount with Rent Free Logic
    rent_total = 0
    prop_total = 0
    
    current = start_date
    while current <= end_date:
        # Check if this month is rent free
        is_free = False
        
        # 1. Check Rule
        if customer.rent_free_rule == 'first_month_active':
            # Is it the first month of contract?
            if (current.year == customer.contract_start.year and 
                current.month == customer.contract_start.month):
                is_free = True
        elif customer.rent_free_rule == 'first_month_year':
            diff_months = (current.year - customer.contract_start.year) * 12 + (current.month - customer.contract_start.month)
            if diff_months % 12 == 0:
                is_free = True
        elif customer.rent_free_rule == 'manual':
            for period in customer.rent_free_periods.all():
                if period.start_date <= current <= period.end_date:
                    is_free = True
                    break
        
        # Add rent if not free
        if not is_free:
            rent_total += (customer.monthly_rent or 0)
        
        prop_total += (customer.monthly_property_fee or 0)
        
        # Advance one month
        current = current + relativedelta(months=1)
        
    # Create Rent Bill
    Bill.objects.create(
        customer=customer,
        bill_type='rent',
        period_start=start_date,
        period_end=end_date,
        deadline_date=deadline,
        amount_total=rent_total,
        amount_paid=0,
        status='pending_pay'
    )
    
    if prop_total > 0:
        Bill.objects.create(
            customer=customer,
            bill_type='property',
            period_start=start_date,
            period_end=end_date,
            deadline_date=deadline,
            amount_total=prop_total,
            amount_paid=0,
            status='pending_pay'
        )

def convert_docx_to_pdf_stream(docx_stream):
    """
    Convert docx stream to pdf stream using LibreOffice
    """
    temp_dir = tempfile.mkdtemp()
    try:
        temp_docx_path = os.path.join(temp_dir, "input.docx")
        with open(temp_docx_path, "wb") as f:
            f.write(docx_stream.getvalue())

        try:
            subprocess.run([
                'soffice', 
                '--headless', 
                '--convert-to', 'pdf', 
                '--outdir', temp_dir, 
                temp_docx_path
            ], check=True, capture_output=True, timeout=30)
        except (FileNotFoundError, subprocess.CalledProcessError):
            raise RuntimeError("LibreOffice conversion failed. Ensure 'soffice' is installed and in PATH.")

        temp_pdf_path = os.path.join(temp_dir, "input.pdf")
        if os.path.exists(temp_pdf_path):
            with open(temp_pdf_path, "rb") as f:
                pdf_stream = io.BytesIO(f.read())
                pdf_stream.seek(0)
                return pdf_stream
        else:
            raise RuntimeError("PDF conversion failed, output file not found")

    finally:
        shutil.rmtree(temp_dir)

def generate_bill_document(bill, doc_type_code, template_id=None, format='docx'):
    """
    Generate a document for the bill.
    Supports 'docx' (Template Filling) and 'pdf' (LibreOffice Conversion).
    """
    # 1. Try to find/verify template
    tmpl_obj = None
    if template_id:
        tmpl_obj = Template.objects.filter(id=template_id).first()
    
    if not tmpl_obj:
        tmpl_obj = Template.objects.filter(type=doc_type_code, is_active=True).order_by('-created_at').first()

    # 【新增：物理路径卫语句】工业级方案要求在渲染前强制检查物理文件是否存在
    if not tmpl_obj or not tmpl_obj.file_path:
        raise FileNotFoundError("未找到对应的文档模板记录")

    template_path = tmpl_obj.file_path.path
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"服务器磁盘丢失物理模板文件: {tmpl_obj.file_path.name}")

    # 2. 准备数据上下文
    # 计算逾期天数
    now = timezone.now().date()
    overdue_days = 0
    if bill.deadline_date and now > bill.deadline_date:
        overdue_days = (now - bill.deadline_date).days
    
    # 计算违约金
    penalty_amount = calculate_penalty(bill)
    
    # 从客户关联的项目中获取收款公司信息
    project = bill.customer.project
    company_name = project.payee_name if project else '园区租赁管理中心'
    bank_account = project.payee_account if project else ''
    bank_name = project.bank_name if project else ''
    
    # 计算清缴截止日期（当前日期 + 7天）
    payment_deadline = now + relativedelta(days=7)
    
    # 中文日期格式
    today_cn = f"{now.year}年{now.month}月{now.day}日"
    payment_deadline_cn = f"{payment_deadline.year}年{payment_deadline.month}月{payment_deadline.day}日"
    
    # 上期截止日期（使用账单的截止日期）
    deadline_date = bill.deadline_date
    if deadline_date:
        deadline_cn = f"{deadline_date.year}年{deadline_date.month}月{deadline_date.day}日"
    else:
        deadline_cn = today_cn
    
    # 完整的占位符数据
    customer = bill.customer
    
    # 缴款方式显示
    payment_method_map = {'bank': '银行转账', 'cash': '现金', 'other': '其他'}
    payment_method_display = payment_method_map.get(customer.payment_method, customer.payment_method or '')
    
    # 缴费周期显示
    payment_freq_map = {'month': '月付', 'quarter': '季付', 'half_year': '半年付', 'year': '年付'}
    payment_freq_display = payment_freq_map.get(customer.payment_frequency, customer.payment_frequency or '')
    
    # 物业费单价计算
    area = float(customer.area or 0)
    if area > 0 and customer.monthly_property_fee:
        unit_price = float(customer.monthly_property_fee) / area
    else:
        unit_price = 0
    
    ctx_data = {
        # 基本信息
        'customer_name': customer.name or '',
        'bill_id': str(bill.id),
        'amount_total': f"{bill.amount_total:,.2f}",
        'amount_cn': number_to_rmb(bill.amount_total),
        'period': f"{bill.period_start} ~ {bill.period_end}",
        'deadline': str(bill.deadline_date),
        'today': str(now),
        'today_cn': today_cn,
        'contact_person': customer.contact_person or '',
        
        # 公司收款信息
        'company_name': company_name,
        'bank_account': bank_account,
        'bank_name': bank_name,
        
        # 物业费通知单专用字段
        'area': f"{area:.2f}" if area else '',
        'unit_price': f"{unit_price:.2f}" if unit_price else '',
        'payment_method': payment_method_display,
        'payment_frequency': payment_freq_display,
        
        # 违约相关
        'overdue_days': str(overdue_days),
        'penalty_amount': f"{penalty_amount:,.2f}",
        'penalty_cn': number_to_rmb(penalty_amount),
        'payment_deadline': payment_deadline_cn,
        
        # 缴费通知单专用
        'date_1': deadline_cn,  # 上期缴费截止日期
        'date_2': today_cn,     # 本期缴费日期
        'sign_date': '______年____月____日',  # 签收日期（空白给客户填写）
        
        # 违约金通知单专用 - 从缴款记录获取数据
        'notice_date': today_cn,  # 告知书送达日期
        'violation_period': f"{bill.period_start} ~ {bill.period_end}",  # 违约期间
    }
    
    # 获取缴款记录填充违约金通知单
    from .models import PaymentRecord
    payment_records = PaymentRecord.objects.filter(bill=bill).order_by('payment_date')
    
    if payment_records.exists():
        # 有缴款记录，使用实际数据
        first_payment = payment_records.first()
        last_payment = payment_records.last() if payment_records.count() > 1 else None
        
        # 第一次缴款
        pay_date_1 = first_payment.payment_date
        ctx_data['pay_date_1'] = f"{pay_date_1.year}年{pay_date_1.month}月{pay_date_1.day}日"
        ctx_data['amount_1'] = f"{first_payment.amount:,.2f}"
        
        # 最后一次清缴（如果有多次缴款）
        if last_payment and last_payment != first_payment:
            pay_date_2 = last_payment.payment_date
            ctx_data['pay_date_2'] = f"{pay_date_2.year}年{pay_date_2.month}月{pay_date_2.day}日"
            ctx_data['amount_2'] = f"{last_payment.amount:,.2f}"
        else:
            # 只有一次缴款，清缴日期留空
            ctx_data['pay_date_2'] = '______年____月____日'
            ctx_data['amount_2'] = '________'
    else:
        # 无缴款记录，使用空白占位符
        ctx_data['pay_date_1'] = '______年____月____日'
        ctx_data['pay_date_2'] = '______年____月____日'
        ctx_data['amount_1'] = '________'
        ctx_data['amount_2'] = '________'

    # 3. 执行填充逻辑
    try:
        from docxtpl import DocxTemplate
        
        if format in ['docx', 'pdf']:
            doc = DocxTemplate(template_path)
            doc.render(ctx_data)
            
            # 保存文档
            docx_stream = io.BytesIO()
            doc.save(docx_stream)
            docx_stream.seek(0)
            
            filename = f"账单_{bill.customer.name}_{bill.id}.docx"
            
            if format == 'docx':
                return filename, docx_stream
            
            if format == 'pdf':
                pdf_stream = convert_docx_to_pdf_stream(docx_stream)
                # 转换后的流也需要确保在起始位置
                if pdf_stream:
                    pdf_stream.seek(0)
                return filename.replace('.docx', '.pdf'), pdf_stream

    except Exception as e:
        raise RuntimeError(f"文档填充失败，请检查模板占位符格式: {str(e)}")

    return None, None

def calculate_penalty(bill):
    """
    Calculate penalty for a bill based on unpaid amount and overdue days.
    """
    """
    Calculate penalty strictly based on the timeline of payments.
    Rule: Penalty = Sum of (Outstanding Balance * Rate * Days) for each period between Breach Notice and Settlement.
    """
    if bill.status == 'paid' and bill.amount_paid >= bill.amount_total:
         # Optionally checking exact payment timing, but if fully paid and closed, usually 0 unless we are generating a historical record?
         # User request: "From Breach Notice... to Settlement". 
         pass
        
    if not bill.breach_sent_at:
        return 0
        
    breach_date = bill.breach_sent_at.date()
    now = timezone.now().date()
    
    # 1. Get all payments made AFTER breach notice
    from .models import PaymentRecord
    payments = PaymentRecord.objects.filter(bill=bill, payment_date__gt=breach_date).order_by('payment_date')
    
    total_penalty = 0.0
    
    # Let's rebuild the balance history.
    
    # Let's rebuild the balance history.
    # Initial Balance at Breach Date = Total Bill Amount - Payments made on or before Breach Date
    paid_before_breach = 0
    pre_payments = PaymentRecord.objects.filter(bill=bill, payment_date__lte=breach_date)
    for p in pre_payments:
        paid_before_breach += float(p.amount)
        
    current_balance = float(bill.amount_total) - paid_before_breach
    
    if current_balance <= 0:
        return 0
        
    rate = float(bill.customer.penalty_rate or 0)
    
    # 2. Iterate through time segments
    last_date = breach_date
    
    for payment in payments:
        p_date = payment.payment_date
        
        if p_date > now: 
            break # Future payments handled? Assume current calculation stops at 'now'.
            
        # Segment Duration
        days = (p_date - last_date).days
        if days > 0:
            segment_penalty = current_balance * rate * days
            total_penalty += segment_penalty
            
        # Reduce Balance
        current_balance -= float(payment.amount)
        last_date = p_date
        
        if current_balance <= 0:
            break
            
    # 3. Final Segment (Last Payment to Now)
    if current_balance > 0:
        days = (now - last_date).days
        if days > 0:
            total_penalty += current_balance * rate * days
            
    return round(total_penalty, 2)




def generate_customer_document(customer, template_id=None, format='docx'):
    """
    生成单个客户的资料卡文档（支持 Word 和 Excel 模板）
    """
    # 获取客户资料卡模板 (type=7)
    if template_id:
        try:
            template = Template.objects.get(id=template_id)
        except Template.DoesNotExist:
            raise FileNotFoundError(f"模板记录不存在(ID={template_id})")
    else:
        template = Template.objects.filter(type=7, is_active=True).first()
        if not template:
            raise FileNotFoundError("未找到客户资料卡模板，请先上传模板")
    
    template_path = os.path.join(settings.MEDIA_ROOT, str(template.file_path))
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"模板文件不存在: {template_path}")
    
    # 准备客户数据
    now = timezone.now()
    today_cn = f"{now.year}年{now.month}月{now.day}日"
    
    # 计算涨幅描述
    def get_rent_increase_desc(c):
        if c.rent_increase_type == 'none':
            return '无'
        period_map = {6: '每半年', 12: '每年', 24: '每两年'}
        period_str = period_map.get(c.rent_increase_period, f'每{c.rent_increase_period}个月')
        if c.rent_increase_type == 'percent' and c.rent_increase_rate:
            return f"{period_str}涨{c.rent_increase_rate}%"
        elif c.rent_increase_type == 'fixed' and c.rent_increase_amount:
            return f"{period_str}涨{c.rent_increase_amount:,.0f}元"
        return '无'
    
    # 计算免租期描述
    def get_rent_free_desc(c):
        if c.rent_free_rule == 'none':
            return '无'
        elif c.rent_free_rule == 'first_month_active':
            return '合同首月'
        elif c.rent_free_rule == 'first_month_year':
            return '每年首月'
        elif c.rent_free_rule == 'manual':
            periods = c.rent_free_periods.all()
            if periods.exists():
                desc = []
                for p in periods:
                    desc.append(f"{p.start_date}至{p.end_date}")
                return ', '.join(desc)
            return '无'
        return '无'
    
    # 获取开票类型显示
    def get_billing_doc_display(c):
        doc_map = {
            'invoice_special': '增值税专用发票',
            'invoice_common': '增值税普通发票',
            'receipt': '收据',
            'none': '无'
        }
        return doc_map.get(c.billing_doc_type, '无')
    
    # 获取缴费周期显示
    def get_payment_freq_display(c):
        freq_map = {'month': '月付', 'quarter': '季付', 'half_year': '半年付', 'year': '年付'}
        return freq_map.get(c.payment_frequency, c.payment_frequency or '')
    
    # 获取支付方式显示
    def get_payment_method_display(c):
        method_map = {'bank': '银行转账', 'cash': '现金', 'other': '其他'}
        return method_map.get(c.payment_method, c.payment_method or '')
    
    # 计算款项明细共计
    def calc_total_amount(c):
        total = 0
        if c.monthly_rent:
            total += float(c.monthly_rent)
        if c.contract_bond:
            total += float(c.contract_bond)
        if c.decoration_bond:
            total += float(c.decoration_bond)
        if c.monthly_property_fee:
            total += float(c.monthly_property_fee)
        return f"{total:,.2f}"
    
    ctx_data = {
        'customer_name': customer.name or '',
        'contact_person': customer.contact_person or '',
        'phone': customer.phone or '',
        'customer_type': '公司' if customer.customer_type == 'company' else '个体户',
        'project_name': customer.project.name if customer.project else '',
        'building_name': customer.building.name if customer.building else '',
        'shop_number': customer.shop_number or '',
        'area': f"{customer.area:,.2f}" if customer.area else '',
        'unit_rent_price': f"{customer.unit_rent_price:,.2f}" if customer.unit_rent_price else '',
        'monthly_rent': f"{customer.monthly_rent:,.2f}" if customer.monthly_rent else '',
        'monthly_property_fee': f"{customer.monthly_property_fee:,.2f}" if customer.monthly_property_fee else '',
        'contract_start': str(customer.contract_start) if customer.contract_start else '',
        'contract_end': str(customer.contract_end) if customer.contract_end else '',
        'contract_bond': f"{customer.contract_bond:,.2f}" if customer.contract_bond else '',
        'decoration_bond': f"{customer.decoration_bond:,.2f}" if customer.decoration_bond else '',
        'sign_date': str(customer.sign_date) if customer.sign_date else '',
        'status': customer.get_status_display() if hasattr(customer, 'get_status_display') else customer.status,
        'today': today_cn,
        
        # 新增占位符
        'rent_increase_desc': get_rent_increase_desc(customer),
        'rent_free_period': get_rent_free_desc(customer),
        'need_invoice': '是' if customer.billing_doc_type and customer.billing_doc_type != 'none' else '否',
        'billing_doc_type': get_billing_doc_display(customer),
        'payment_frequency': get_payment_freq_display(customer),
        'payment_method': get_payment_method_display(customer),
        'payment_day_desc': f"提前{customer.advance_notice_days}天" if customer.advance_notice_days else '',
        'total_amount': calc_total_amount(customer),
        'company_name': customer.project.payee_name if customer.project else '',
    }
    
    # 检测模板类型
    file_ext = os.path.splitext(template_path)[1].lower()
    
    try:
        if file_ext in ['.xlsx', '.xls']:
            # Excel 模板
            from openpyxl import load_workbook
            import re
            
            wb = load_workbook(template_path)
            
            # 遍历所有工作表
            for sheet in wb.worksheets:
                for row in sheet.iter_rows():
                    for cell in row:
                        if cell.value and isinstance(cell.value, str):
                            # 替换占位符 {{ variable }}
                            new_value = cell.value
                            for key, value in ctx_data.items():
                                new_value = re.sub(r'\{\{\s*' + key + r'\s*\}\}', str(value), new_value)
                            if new_value != cell.value:
                                cell.value = new_value
            
            xlsx_stream = io.BytesIO()
            wb.save(xlsx_stream)
            xlsx_stream.seek(0)
            
            filename = f"客户资料_{customer.name}_{customer.id}.xlsx"
            return filename, xlsx_stream
            
        else:
            # Word 模板
            from docxtpl import DocxTemplate
            
            doc = DocxTemplate(template_path)
            doc.render(ctx_data)
            
            docx_stream = io.BytesIO()
            doc.save(docx_stream)
            docx_stream.seek(0)
            
            filename = f"客户资料_{customer.name}_{customer.id}.docx"
            return filename, docx_stream
        
    except Exception as e:
        raise RuntimeError(f"客户文档生成失败: {str(e)}")


def batch_generate_customer_documents(customers, template_id=None):
    """
    批量生成客户资料卡文档，合并到一个文件后打包为ZIP
    customers: QuerySet or list of Customer objects
    返回: (filename, zip_stream)
    """
    import zipfile
    from docx import Document
    from docxcompose.composer import Composer
    
    if not customers:
        raise ValueError("没有选择客户")
    
    # 获取模板
    if template_id:
        try:
            template = Template.objects.get(id=template_id)
        except Template.DoesNotExist:
            raise FileNotFoundError(f"模板记录不存在(ID={template_id})")
    else:
        template = Template.objects.filter(type=7, is_active=True).first()
        if not template:
            raise FileNotFoundError("未找到客户资料卡模板，请先上传模板")
    
    template_path = os.path.join(settings.MEDIA_ROOT, str(template.file_path))
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"模板文件不存在: {template_path}")
    
    # 生成每个客户的文档并合并
    doc_streams = []
    for customer in customers:
        try:
            filename, doc_stream = generate_customer_document(customer, template_id)
            doc_streams.append((filename, doc_stream))
        except Exception as e:
            print(f"生成客户 {customer.name} 文档失败: {e}")
            continue
    
    if not doc_streams:
        raise RuntimeError("没有成功生成任何客户文档")
    
    # Detect format and decide whether to merge
    is_all_docx = True
    for fname, _ in doc_streams:
        if not fname.lower().endswith('.docx'):
            is_all_docx = False
            break
    
    # Pack into ZIP
    zip_stream = io.BytesIO()
    with zipfile.ZipFile(zip_stream, 'w', zipfile.ZIP_DEFLATED) as zf:
        if is_all_docx and len(doc_streams) > 1:
            try:
                # Attempt to merge Word documents
                first_name, first_stream = doc_streams[0]
                first_stream.seek(0)
                master = Document(first_stream)
                composer = Composer(master)
                
                for _, stream in doc_streams[1:]:
                    stream.seek(0)
                    doc = Document(stream)
                    composer.append(doc)
                
                merged_stream = io.BytesIO()
                composer.save(merged_stream)
                merged_stream.seek(0)
                zf.writestr('客户资料汇总.docx', merged_stream.read())
                
            except Exception as e:
                # Merge failed, fallback to individual files
                print(f"Merge failed, falling back to individual files: {e}")
                for fname, stream in doc_streams:
                    stream.seek(0)
                    zf.writestr(fname, stream.read())
        elif is_all_docx and len(doc_streams) == 1:
            # Single Docx
            fname, stream = doc_streams[0]
            stream.seek(0)
            zf.writestr(fname, stream.read())
        else:
            # Excel or mixed, save individually
            for fname, stream in doc_streams:
                stream.seek(0)
                zf.writestr(fname, stream.read())

    zip_stream.seek(0)
    filename = f"客户资料批量导出_{timezone.now().strftime('%Y%m%d_%H%M%S')}.zip"
    
    return filename, zip_stream


# ========== 账单自动化通知服务函数 ==========

def add_working_days(start_date, num_days):
    """
    计算从 start_date 开始的 num_days 个工作日后的日期
    工作日定义：周一到周五（不含节假日，简化实现）
    """
    current = start_date
    days_added = 0
    while days_added < num_days:
        current += relativedelta(days=1)
        # 周一=0, 周日=6
        if current.weekday() < 5:  # 周一到周五
            days_added += 1
    return current


def get_notification_date(customer, period_start):
    """
    根据客户设置计算缴费通知日期
    通知日 = 账单周期开始日 - 提前付款天数
    """
    advance_days = customer.advance_notice_days or 1
    notification_date = period_start - relativedelta(days=advance_days)
    return notification_date


def calculate_bill_amount(customer, bill_type, period_start, period_end):
    """
    计算账单金额，考虑免租期规则
    """
    if bill_type == 'rent':
        base_monthly = customer.monthly_rent or 0
    else:
        base_monthly = customer.monthly_property_fee or 0
    
    total = 0
    current = period_start
    
    while current <= period_end:
        is_free = False
        
        # 仅租金账单适用免租期
        if bill_type == 'rent':
            if customer.rent_free_rule == 'first_month_active':
                # 合同首月免租
                if (current.year == customer.contract_start.year and 
                    current.month == customer.contract_start.month):
                    is_free = True
            elif customer.rent_free_rule == 'first_month_year':
                # 每年首月免租（从合同开始计算）
                diff_months = (current.year - customer.contract_start.year) * 12 + (current.month - customer.contract_start.month)
                if diff_months % 12 == 0:
                    is_free = True
            elif customer.rent_free_rule == 'manual':
                # 手动指定免租期
                for period in customer.rent_free_periods.all():
                    if period.start_date <= current <= period.end_date:
                        is_free = True
                        break
        
        if not is_free:
            total += float(base_monthly)
        
        # 下一个月
        current = current + relativedelta(months=1)
    
    return total


def auto_generate_next_bills():
    """
    自动生成下期账单
    遍历所有在租客户，检查是否需要生成新账单
    """
    from .models import Customer, Bill
    
    today = timezone.now().date()
    generated_count = 0
    
    # 获取所有在租客户
    active_customers = Customer.objects.filter(status='active', contract_end__gte=today)
    
    for customer in active_customers:
        if not customer.contract_start or not customer.contract_end:
            continue
        
        # 获取缴费周期对应的月数
        freq_months = {'month': 1, 'quarter': 3, 'half_year': 6, 'year': 12}
        months = freq_months.get(customer.payment_frequency, 3)
        
        # 检查租金账单
        last_rent_bill = Bill.objects.filter(
            customer=customer, 
            bill_type='rent'
        ).order_by('-period_end').first()
        
        if last_rent_bill:
            next_start = last_rent_bill.period_end + relativedelta(days=1)
        else:
            next_start = customer.contract_start
        
        # 计算通知日
        notification_date = get_notification_date(customer, next_start)
        
        # 如果通知日已到或已过，且下期账单不存在，则生成
        if notification_date <= today and next_start <= customer.contract_end:
            # 检查是否已存在该期账单
            existing = Bill.objects.filter(
                customer=customer,
                bill_type='rent',
                period_start=next_start
            ).exists()
            
            if not existing:
                next_end = next_start + relativedelta(months=months) - relativedelta(days=1)
                if next_end > customer.contract_end:
                    next_end = customer.contract_end
                
                # 计算金额（考虑免租期）
                amount = calculate_bill_amount(customer, 'rent', next_start, next_end)
                
                Bill.objects.create(
                    customer=customer,
                    bill_type='rent',
                    period_start=next_start,
                    period_end=next_end,
                    deadline_date=next_start,  # 截止日期为账期开始日
                    amount_total=amount,
                    amount_paid=0,
                    status='pending_notify'
                )
                generated_count += 1
        
        # 检查物业费账单（类似逻辑）
        last_property_bill = Bill.objects.filter(
            customer=customer, 
            bill_type='property'
        ).order_by('-period_end').first()
        
        if last_property_bill:
            next_start = last_property_bill.period_end + relativedelta(days=1)
        else:
            next_start = customer.contract_start
        
        notification_date = get_notification_date(customer, next_start)
        
        if notification_date <= today and next_start <= customer.contract_end:
            existing = Bill.objects.filter(
                customer=customer,
                bill_type='property',
                period_start=next_start
            ).exists()
            
            if not existing and customer.monthly_property_fee:
                next_end = next_start + relativedelta(months=months) - relativedelta(days=1)
                if next_end > customer.contract_end:
                    next_end = customer.contract_end
                
                amount = calculate_bill_amount(customer, 'property', next_start, next_end)
                
                Bill.objects.create(
                    customer=customer,
                    bill_type='property',
                    period_start=next_start,
                    period_end=next_end,
                    deadline_date=next_start,
                    amount_total=amount,
                    amount_paid=0,
                    status='pending_notify'
                )
                generated_count += 1
    
    return f"Generated {generated_count} new bills."


def check_and_send_payment_notices():
    """
    检查并标记需要发送缴费通知的账单
    状态流转: pending_notify -> pending_pay
    """
    from .models import Bill
    
    today = timezone.now().date()
    now = timezone.now()
    
    # 找到所有待通知的账单
    pending_bills = Bill.objects.filter(status='pending_notify')
    
    updated_count = 0
    for bill in pending_bills:
        customer = bill.customer
        notification_date = get_notification_date(customer, bill.period_start)
        
        # 如果已到通知日
        if today >= notification_date:
            bill.status = 'pending_pay'
            bill.notice_sent_at = now
            bill.save()
            updated_count += 1
    
    return f"Sent {updated_count} payment notices."


def check_and_send_breach_notices():
    """
    检查并标记需要发送违约告知的账单
    状态流转: pending_pay -> overdue -> breach_notified
    触发条件: 超过截止日期未付款
    """
    from .models import Bill
    
    today = timezone.now().date()
    now = timezone.now()
    
    # 找到待付款且已过截止日的账单
    overdue_bills = Bill.objects.filter(
        status='pending_pay',
        deadline_date__lt=today
    )
    
    # 先标记为逾期
    for bill in overdue_bills:
        bill.status = 'overdue'
        bill.save()
    
    # 对逾期账单发送违约告知（逾期当天即发送）
    overdue_to_notify = Bill.objects.filter(
        status='overdue',
        breach_sent_at__isnull=True
    )
    
    updated_count = 0
    for bill in overdue_to_notify:
        bill.status = 'breach_notified'
        bill.breach_sent_at = now
        bill.save()
        updated_count += 1
    
    return f"Sent {updated_count} breach notices."


def check_and_send_penalty_notices():
    """
    检查并标记需要发送违约金通知的账单
    状态流转: breach_notified -> penalty_notified
    触发条件: 违约告知发出后7个工作日仍未缴清
    """
    from .models import Bill
    
    today = timezone.now().date()
    now = timezone.now()
    
    # 找到已发违约告知的账单
    breach_bills = Bill.objects.filter(
        status='breach_notified',
        breach_sent_at__isnull=False,
        penalty_sent_at__isnull=True
    )
    
    updated_count = 0
    for bill in breach_bills:
        # 计算7个工作日后的日期
        breach_date = bill.breach_sent_at.date()
        penalty_trigger_date = add_working_days(breach_date, 7)
        
        # 如果已过7个工作日且未缴清
        if today >= penalty_trigger_date and bill.amount_paid < bill.amount_total:
            bill.status = 'penalty_notified'
            bill.penalty_sent_at = now
            bill.save()
            updated_count += 1
    
    return f"Sent {updated_count} penalty notices."


def calculate_penalty_amount(bill):
    # This function is deprecated and replaced by the strict logic in calculate_penalty
    return calculate_penalty(bill)

