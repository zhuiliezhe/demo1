from rest_framework import viewsets, decorators, response, permissions
from django.conf import settings
from .models import Customer, Bill, DunningRecord, PaymentRecord
from .serializers import CustomerSerializer, BillSerializer, DunningRecordSerializer, PaymentRecordSerializer

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    filterset_fields = ['project', 'building', 'status']

    def perform_create(self, serializer):
        # If admin, active. If staff, pending.
        user = self.request.user
        status = 'active'
        if user.role != 'admin':
            status = 'pending'
        
        customer = serializer.save(status=status)
        
        # Only generate bills if active
        if status == 'active':
            from .services import generate_bills_for_customer
            generate_bills_for_customer(customer)

    @decorators.action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        customer = self.get_object()
        if request.user.role != 'admin':
             return response.Response({'error': 'Permission denied'}, status=403)
             
        if customer.status == 'pending':
            customer.status = 'active'
            customer.save()
            # Generate bills upon approval
            from .services import generate_bills_for_customer
            generate_bills_for_customer(customer)
            return response.Response({'status': 'active'})
        return response.Response({'status': customer.status})
    
    @decorators.action(detail=True, methods=['get'], permission_classes=[permissions.AllowAny])
    def export_document(self, request, pk=None):
        """导出单个客户资料卡"""
        from django.http import FileResponse
        from .services import generate_customer_document
        
        # 支持通过 query param 传递 token (用于浏览器直接下载)
        user = request.user
        if not user or user.is_anonymous:
            token = request.query_params.get('token')
            if token:
                from rest_framework_simplejwt.authentication import JWTAuthentication
                try:
                    auth = JWTAuthentication()
                    validated_token = auth.get_validated_token(token)
                    user = auth.get_user(validated_token)
                except:
                    return response.Response({'error': 'Invalid token'}, status=401)
        
        if not user or user.is_anonymous:
            return response.Response({'error': 'Authentication required'}, status=401)
        
        customer = self.get_object()
        template_id = request.query_params.get('template_id')
        
        try:
            filename, file_stream = generate_customer_document(customer, template_id)
            file_stream.seek(0)
            
            # 根据文件扩展名设置 content_type
            if filename.endswith('.xlsx'):
                content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            else:
                content_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            
            resp = FileResponse(file_stream, as_attachment=True, filename=filename, content_type=content_type)
            # 使用 RFC 5987 格式编码文件名
            from urllib.parse import quote
            encoded_filename = quote(filename, safe='')
            resp['Content-Disposition'] = f"attachment; filename=\"document.{filename.split('.')[-1]}\"; filename*=UTF-8''{encoded_filename}"
            resp['Access-Control-Expose-Headers'] = 'Content-Disposition'
            return resp
            
        except FileNotFoundError as e:
            return response.Response({'error': str(e)}, status=400)
        except Exception as e:
            return response.Response({'error': f"导出失败: {str(e)}"}, status=400)
    
    @decorators.action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def batch_export(self, request):
        """批量导出客户资料卡（合并为一个文件打包成ZIP）"""
        from django.http import FileResponse
        from .services import batch_generate_customer_documents
        
        # 1. Manual authentication support (for browser form submission)
        user = request.user
        if not user or user.is_anonymous:
            token = request.data.get('token')
            if token:
                from rest_framework_simplejwt.authentication import JWTAuthentication
                try:
                    auth = JWTAuthentication()
                    validated_token = auth.get_validated_token(token)
                    user = auth.get_user(validated_token)
                except:
                    return response.Response({'error': 'Invalid token'}, status=401)
        
        if not user or user.is_anonymous:
            return response.Response({'error': 'Authentication required'}, status=401)
        
        customer_ids = request.data.get('customer_ids', [])
        
        # Support comma-separated string (for HTML form submission)
        if isinstance(customer_ids, str):
            if ',' in customer_ids:
                customer_ids = [cid.strip() for cid in customer_ids.split(',') if cid.strip()]
            elif customer_ids:
                customer_ids = [customer_ids]
            else:
                customer_ids = []

        template_id = request.data.get('template_id')
        
        if not customer_ids:
            return response.Response({'error': '请选择要导出的客户'}, status=400)
        
        customers = Customer.objects.filter(id__in=customer_ids)
        if not customers.exists():
            return response.Response({'error': '未找到选中的客户'}, status=400)
        
        try:
            filename, zip_stream = batch_generate_customer_documents(customers, template_id)
            zip_stream.seek(0)
            
            resp = FileResponse(zip_stream, as_attachment=True, filename=filename, content_type='application/zip')
            # 使用 RFC 5987 格式编码文件名
            from urllib.parse import quote
            encoded_filename = quote(filename, safe='')
            resp['Content-Disposition'] = f"attachment; filename=\"export.zip\"; filename*=UTF-8''{encoded_filename}"
            resp['Access-Control-Expose-Headers'] = 'Content-Disposition'
            return resp
            
        except FileNotFoundError as e:
            return response.Response({'error': str(e)}, status=400)
        except Exception as e:
            return response.Response({'error': f"批量导出失败: {str(e)}"}, status=400)

class BillViewSet(viewsets.ModelViewSet):
    queryset = Bill.objects.all()
    serializer_class = BillSerializer
    filterset_fields = ['customer', 'status', 'bill_type']

    @decorators.action(detail=True, methods=['get'], permission_classes=[permissions.AllowAny])
    def generate_document(self, request, pk=None):
        # 1. Manual authentication support (for browser native download/redirect)
        user = request.user
        if not user or user.is_anonymous:
            token = request.query_params.get('token')
            if token:
                from rest_framework_simplejwt.authentication import JWTAuthentication
                try:
                    auth = JWTAuthentication()
                    validated_token = auth.get_validated_token(token)
                    user = auth.get_user(validated_token)
                except:
                    # If token is provided but invalid, we should still fail
                    return response.Response({'error': 'Invalid token'}, status=401)
        
        if not user or user.is_anonymous:
            # This handles both missing headers and missing/invalid query token
            return response.Response({'error': 'Authentication required'}, status=401)
        
        # Override the request user for the rest of the action
        request._user = user 
        
        bill = self.get_object()
        
        doc_type_mapping = {
            'rent_notice': 1,
            'property_notice': 2,
            'rent_breach': 3,
            'property_breach': 4,
            'rent_penalty': 5,
            'property_penalty': 6
        }
        doc_type_str = request.query_params.get('doc_type')
        doc_type_code = doc_type_mapping.get(doc_type_str)
        
        if not doc_type_code:
            return response.Response({'error': 'Invalid doc_type'}, status=400)
            
        template_id = request.query_params.get('template_id')
        doc_format = request.query_params.get('doc_format', 'docx')

        from .services import generate_bill_document
        from django.http import FileResponse
        try:
            filename, file_stream = generate_bill_document(bill, doc_type_code, template_id=template_id, format=doc_format)
            
            # 方案中的核心要求：重置流指针，确保即使 services.py 漏掉也能从头读取
            file_stream.seek(0) 

            # 检测 Content-Type
            content_type = 'application/octet-stream'
            if filename.endswith('.docx'):
                content_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            elif filename.endswith('.pdf'):
                content_type = 'application/pdf'

            resp = FileResponse(file_stream, as_attachment=True, filename=filename, content_type=content_type)
            # 使用 RFC 5987 格式编码文件名，确保中文文件名在所有浏览器中正确显示
            from urllib.parse import quote
            encoded_filename = quote(filename, safe='')
            # 同时提供 filename 和 filename* 以兼容旧版和新版浏览器
            resp['Content-Disposition'] = f"attachment; filename=\"document.{filename.split('.')[-1]}\"; filename*=UTF-8''{encoded_filename}"
            resp['Access-Control-Expose-Headers'] = 'Content-Disposition'
            
            # Record generation
            DunningRecord.objects.create(
                bill=bill,
                doc_type=doc_type_code,
                file_snapshot='streamed'
            )
            return resp
            
        except FileNotFoundError as e:
            # 捕获物理文件丢失，返回清晰的 400 JSON 错误
            return response.Response({'error': str(e)}, status=400)
        except Exception as e:
            # 捕获其他运行时错误
            return response.Response({'error': f"生成失败: {str(e)}"}, status=400)

    @decorators.action(detail=False, methods=['post'])
    def run_automation(self, request):
        """
        手动触发账单自动化任务
        管理员可通过此接口手动执行账单生成和通知任务
        """
        if request.user.role != 'admin':
            return response.Response({'error': '仅管理员可执行此操作'}, status=403)
        
        from .services import (
            auto_generate_next_bills,
            check_and_send_payment_notices,
            check_and_send_breach_notices,
            check_and_send_penalty_notices
        )
        
        results = {}
        
        # 执行哪些任务（可选参数）
        tasks = request.data.get('tasks', ['all'])
        
        if 'all' in tasks or 'generate_bills' in tasks:
            results['generate_bills'] = auto_generate_next_bills()
        
        if 'all' in tasks or 'payment_notices' in tasks:
            results['payment_notices'] = check_and_send_payment_notices()
        
        if 'all' in tasks or 'breach_notices' in tasks:
            results['breach_notices'] = check_and_send_breach_notices()
        
        if 'all' in tasks or 'penalty_notices' in tasks:
            results['penalty_notices'] = check_and_send_penalty_notices()
        
        return response.Response({'success': True, 'results': results})

class DunningRecordViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DunningRecord.objects.all()
    serializer_class = DunningRecordSerializer


class PaymentRecordViewSet(viewsets.ModelViewSet):
    """缴款记录 ViewSet"""
    queryset = PaymentRecord.objects.all()
    serializer_class = PaymentRecordSerializer
    filterset_fields = ['payment_type']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        bill_id = self.request.query_params.get('bill')
        if bill_id and str(bill_id).isdigit():
            queryset = queryset.filter(bill_id=bill_id)
        return queryset.select_related('bill', 'bill__customer')
    
    def perform_create(self, serializer):
        """创建缴款记录后，更新账单的已付金额和状态"""
        payment = serializer.save()
        bill = payment.bill
        
        # 更新账单已付金额
        from django.db.models import Sum
        total_paid = bill.payment_records.aggregate(total=Sum('amount'))['total'] or 0
        
        # Validation: Prevent overpayment
        # Note: 'bill' field is already set on 'payment' object but transaction is not committed?
        # Actually perform_create is called after serializer.save() which saves the instance.
        # But we can still rollback or error out? 
        # Ideally validation should be in serializer 'validate' method.
        # However, for this fix, we will check here. If invalid, we delete the payment and error.
        
        from rest_framework.exceptions import ValidationError
        from decimal import Decimal
        
        # Recalculate total including this new payment
        # 'bill.payment_records' includes the new payment because it was saved in serializer.save()
        total_paid_after = bill.payment_records.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        
        # Buffer of 0.01 for float issues
        if total_paid_after > bill.amount_total + Decimal('0.01'):
            print(f"DEBUG PAYMENT FAIL: TotalAfter={total_paid_after}, BillTotal={bill.amount_total}, Threshold={bill.amount_total + Decimal('0.01')}")
            # Rollback: delete the invalid payment
            payment.delete()
            raise ValidationError(f"付款金额过大！当前未结余额为: {(bill.amount_total - (total_paid_after - payment.amount)):.2f}")

        bill.amount_paid = total_paid_after
        
        # Status Logic
        if bill.amount_paid >= bill.amount_total - Decimal('0.01'):
            bill.status = 'paid'
            from django.utils import timezone
            # Set payment date to the record's date
            bill.payment_date = payment.payment_date
        else:
            # Partial Payment Logic
            # If currently in a critical status (overdue, breach, penalty), DO NOT revert to 'pending_pay'
            # We want to keep tracking it as overdue until fully paid.
            critical_statuses = ['overdue', 'breach_notified', 'penalty_notified']
            if bill.status not in critical_statuses:
                bill.status = 'pending_pay'
        
        bill.save()
