from rest_framework import serializers
from .models import Customer, Bill, DunningRecord, RentFreePeriod, PaymentRecord
from apps.settings.serializers import ProjectSerializer, BuildingSerializer

class RentFreePeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = RentFreePeriod
        fields = ['id', 'start_date', 'end_date']

class CustomerSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source='project.name', read_only=True)
    building_name = serializers.CharField(source='building.name', read_only=True)
    rent_free_periods = RentFreePeriodSerializer(many=True, required=False)
    
    class Meta:
        model = Customer
        fields = '__all__'
        
    def create(self, validated_data):
        periods_data = validated_data.pop('rent_free_periods', [])
        customer = Customer.objects.create(**validated_data)
        for p_data in periods_data:
            RentFreePeriod.objects.create(customer=customer, **p_data)
        return customer

    def update(self, instance, validated_data):
        periods_data = validated_data.pop('rent_free_periods', None)
        
        # Update normal fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update rent free periods (Full replacement strategy for simplicity)
        if periods_data is not None:
            instance.rent_free_periods.all().delete()
            for p_data in periods_data:
                RentFreePeriod.objects.create(customer=instance, **p_data)
                
        return instance

class BillSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    
    class Meta:
        model = Bill
        fields = '__all__'

class DunningRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = DunningRecord
        fields = '__all__'


class PaymentRecordSerializer(serializers.ModelSerializer):
    """缴款记录序列化器"""
    bill_info = serializers.SerializerMethodField(read_only=True)
    customer_name = serializers.CharField(source='bill.customer.name', read_only=True)
    payment_type_display = serializers.CharField(source='get_payment_type_display', read_only=True)
    
    class Meta:
        model = PaymentRecord
        fields = ['id', 'bill', 'bill_info', 'customer_name', 'payment_date', 'amount', 
                  'payment_type', 'payment_type_display', 'remark', 'created_at']
        read_only_fields = ['created_at']
    
    def get_bill_info(self, obj):
        return f"{obj.bill.get_bill_type_display()} - {obj.bill.period_start} ~ {obj.bill.period_end}"
