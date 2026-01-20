from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, BillViewSet, DunningRecordViewSet, PaymentRecordViewSet
from .report_views import ReportViewSet

router = DefaultRouter()
router.register(r'customers', CustomerViewSet)
router.register(r'bills', BillViewSet)
router.register(r'dunning-records', DunningRecordViewSet)
router.register(r'payment-records', PaymentRecordViewSet)
router.register(r'reports', ReportViewSet, basename='reports')

urlpatterns = [
    path('', include(router.urls)),
]
