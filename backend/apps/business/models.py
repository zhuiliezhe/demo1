from django.db import models
from apps.settings.models import Project, Building

class Customer(models.Model):
    name = models.CharField(max_length=100, blank=True, default='')
    contact_person = models.CharField(max_length=50, blank=True, default='')
    phone = models.CharField(max_length=20, blank=True, default='')
    
    # Customer Type (replacing email)
    CUSTOMER_TYPE_CHOICES = (
        ('company', '公司'),
        ('individual', '个体户'),
    )
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPE_CHOICES, default='company', verbose_name='客户性质')
    
    project = models.ForeignKey(Project, on_delete=models.PROTECT, null=True, blank=True)
    building = models.ForeignKey(Building, on_delete=models.PROTECT, null=True, blank=True)
    shop_number = models.CharField(max_length=50, verbose_name='商铺号', null=True, blank=True)
    area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Contract Info
    contract_start = models.DateField(null=True, blank=True)
    contract_end = models.DateField(null=True, blank=True)
    penalty_rate = models.DecimalField(max_digits=5, decimal_places=4, default=0.001, help_text="Daily penalty rate, e.g. 0.001", null=True, blank=True)
    
    # Financial Info
    monthly_rent = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    monthly_property_fee = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    unit_rent_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='租赁单价(元/平)', help_text='成交租赁的单价')
    contract_bond = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="履约保证金", null=True, blank=True)
    decoration_bond = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="装修保证金", null=True, blank=True)
    
    # Rent Increase Rules (涨幅规则)
    INCREASE_TYPE_CHOICES = (
        ('none', '无涨幅'),
        ('percent', '百分比涨幅'),
        ('fixed', '固定金额涨幅'),
    )
    rent_increase_type = models.CharField(max_length=20, choices=INCREASE_TYPE_CHOICES, default='none', verbose_name='涨幅类型')
    rent_increase_period = models.IntegerField(default=12, help_text="涨幅周期(月)", verbose_name='涨幅周期')
    rent_increase_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="百分比涨幅值，如5表示5%", verbose_name='百分比涨幅')
    rent_increase_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, help_text="固定金额涨幅值", verbose_name='固定金额涨幅')
    
    # Payment Rules
    PAY_FREQ_CHOICES = (
        ('month', '月付'),
        ('quarter', '季付'),
        ('half_year', '半年付'),
        ('year', '年付')
    )
    payment_frequency = models.CharField(max_length=20, choices=PAY_FREQ_CHOICES, default='quarter', null=True, blank=True, verbose_name='缴费周期')
    
    PAY_METHOD_CHOICES = (
        ('bank', '银行转账'),
        ('cash', '现金'),
        ('other', '其他')
    )
    payment_method = models.CharField(max_length=20, choices=PAY_METHOD_CHOICES, default='bank', null=True, blank=True, verbose_name='支付方式')
    
    # Payment Day (Renamed to Advance Notice Days)
    advance_notice_days = models.IntegerField(default=1, help_text="提前多少天发出缴费通知", verbose_name='提前通知天数')
    
    # Billing Doc Info
    DOC_TYPE_CHOICES = (
        ('invoice_special', '增值税专用发票'),
        ('invoice_common', '增值税普通发票'),
        ('receipt', '收据'),
        ('none', '无')
    )
    billing_doc_type = models.CharField(max_length=20, choices=DOC_TYPE_CHOICES, default='none', null=True, blank=True, verbose_name='开票类型')
    
    # Signing Info
    sign_date = models.DateField(null=True, blank=True)
    
    next_rent_date = models.DateField(null=True, blank=True)
    next_property_date = models.DateField(null=True, blank=True)
    
    status = models.CharField(max_length=20, default='active', choices=(('active','Active'),('pending','Pending Approval'),('ended','Ended')))

    # Rent Free Rules
    RULE_CHOICES = (
        ('none', 'None'),
        ('manual', 'Manual Periods'),
        ('first_month_active', 'First Month of Contract'),
        ('first_month_year', 'First Month of Every Year')
    )
    rent_free_rule = models.CharField(max_length=50, choices=RULE_CHOICES, default='none')

    class Meta:
        db_table = 'biz_customer'

class RentFreePeriod(models.Model):
    customer = models.ForeignKey(Customer, related_name='rent_free_periods', on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    
    class Meta:
        db_table = 'biz_rent_free_period'



class Bill(models.Model):
    TYPE_CHOICES = (('rent','Rent'), ('property','Property Fee'))
    STATUS_CHOICES = (
        ('pending_notify', '待通知'),        # 账单已生成，等待通知日
        ('pending_pay', '待支付'),            # 已发缴费通知，等待付款
        ('overdue', '已逾期'),                # 超过截止日未付（未发违约告知）
        ('breach_notified', '已发违约告知'),   # 已发违约告知书
        ('penalty_notified', '已发违约金通知'), # 已发违约金通知单
        ('paid', '已支付'),
        ('bad_debt', '坏账'),
    )
    bill_type = models.CharField(max_length=20, choices=TYPE_CHOICES, db_column='type')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    
    period_start = models.DateField()
    period_end = models.DateField()
    deadline_date = models.DateField()
    
    amount_total = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_notify')
    payment_date = models.DateTimeField(null=True, blank=True)
    
    # 通知时间追踪
    notice_sent_at = models.DateTimeField(null=True, blank=True, verbose_name='缴费通知发送时间')
    breach_sent_at = models.DateTimeField(null=True, blank=True, verbose_name='违约告知发送时间')
    penalty_sent_at = models.DateTimeField(null=True, blank=True, verbose_name='违约金通知发送时间')
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'biz_bill'

class DunningRecord(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE)
    doc_type = models.IntegerField() # 1,2,3,4
    generated_at = models.DateTimeField(auto_now_add=True)
    penalty_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    file_snapshot = models.CharField(max_length=255)

    class Meta:
        db_table = 'biz_dunning_record'


class PaymentRecord(models.Model):
    """缴款记录 - 记录客户的实际缴款信息"""
    PAYMENT_TYPE_CHOICES = (
        ('partial', '部分缴款'),
        ('full', '全额缴款'),
    )
    
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='payment_records')
    payment_date = models.DateField(verbose_name='缴款日期')
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='缴款金额')
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES, default='partial', verbose_name='缴款类型')
    remark = models.TextField(blank=True, default='', verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'biz_payment_record'
        ordering = ['payment_date']
    
    def __str__(self):
        return f"{self.bill.customer.name} - {self.payment_date} - {self.amount}"
