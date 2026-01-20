from django.db import models

class Project(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    payee_name = models.CharField(max_length=100)
    payee_account = models.CharField(max_length=100)
    bank_name = models.CharField(max_length=100)

    class Meta:
        db_table = 'sys_project'

class Building(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='buildings')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)

    class Meta:
        db_table = 'sys_building'
        unique_together = ('project', 'code')

class Template(models.Model):
    TYPE_CHOICES = (
        (1, '租金缴费通知单'),
        (2, '物业费缴费通知单'),
        (3, '租金违约情况告知书'),
        (4, '物业费违约情况告知书'),
        (5, '租金违约金通知单'),
        (6, '物业费违约金通知单'),
        (7, '客户资料卡'),
    )
    type = models.IntegerField(choices=TYPE_CHOICES)
    name = models.CharField(max_length=255, blank=True)
    file_path = models.FileField(upload_to='templates/')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sys_template'
