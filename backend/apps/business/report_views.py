import csv
from django.http import HttpResponse
from rest_framework import viewsets, decorators, response, permissions
from .models import Bill
from django.db.models import Sum

class ReportViewSet(viewsets.ViewSet):
    """
    Simple ViewSet for Reporting
    """
    
    @decorators.action(detail=False, methods=['get'])
    def income_stats(self, request):
        """
        Get total income stats
        """
        total_rec = Bill.objects.aggregate(Sum('amount_total'))['amount_total__sum'] or 0
        total_paid = Bill.objects.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
        return response.Response({
            'total_receivable': total_rec,
            'total_paid': total_paid,
            'outstanding': total_rec - total_paid
        })

    @decorators.action(detail=False, methods=['get'], permission_classes=[permissions.AllowAny])
    def export_bills(self, request):
        """
        Export bills to CSV with filters (supports query token auth for native redirect)
        """
        # --- Industrial-Grade Manual Auth ---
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
        # ------------------------------------

        status = request.query_params.get('status')
        bill_type = request.query_params.get('bill_type')
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="bills_report.csv"'
        
        # Add BOM for Excel Chinese support
        response.write(u'\ufeff'.encode('utf8'))

        writer = csv.writer(response)
        writer.writerow(['ID', 'Customer', 'Type', 'Period Start', 'Period End', 'Amount', 'Status'])

        qs = Bill.objects.select_related('customer').all()
        if status:
            qs = qs.filter(status=status)
        if bill_type:
            qs = qs.filter(bill_type=bill_type)
            
        for bill in qs:
            writer.writerow([
                bill.id,
                bill.customer.name,
                bill.bill_type,
                bill.period_start,
                bill.period_end,
                bill.amount_total,
                bill.status
            ])

        return response

    @decorators.action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """
        Get aggregated stats for the dashboard
        """
        try:
            from .models import Customer
            
            # 1. Active Customers (Assuming all customers in DB are 'active' or checking status if exists)
            # Check if 'status' field exists on Customer, if not just count all.
            # Based on previous code, Customer has 'status'.
            active_customers = Customer.objects.filter(status='active').count()
            
            # 2. Pending Rent (Total Receivables - Total Paid for bills that are NOT paid)
            # We consider statuses: pending_notify, pending_pay, overdue
            pending_bills = Bill.objects.filter(status__in=['pending_notify', 'pending_pay', 'overdue'])
            total_pending = 0
            for bill in pending_bills:
                total_pending += (bill.amount_total - bill.amount_paid)
                
            # 3. Overdue Count
            overdue_count = Bill.objects.filter(status='overdue').count()
            
            return response.Response({
                'customer_count': active_customers,
                'pending_rent': total_pending,
                'overdue_count': overdue_count
            })
        except Exception as e:
            import traceback
            traceback.print_exc()
            return response.Response({'error': str(e), 'trace': traceback.format_exc()}, status=500)
    @decorators.action(detail=False, methods=['get'])
    def analysis(self, request):
        """
        Historical analysis of collected rent/property fees.
        Params: start_date, end_date, customer_id, project_id
        """
        from django.db.models.functions import TruncMonth
        from django.db.models import Sum
        
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        customer_id = request.query_params.get('customer_id')
        project_id = request.query_params.get('project_id')
        
        # Base query: Paid bills
        qs = Bill.objects.filter(status='paid', payment_date__isnull=False)
        
        if start_date:
            qs = qs.filter(payment_date__date__gte=start_date)
        if end_date:
            qs = qs.filter(payment_date__date__lte=end_date)
            
        if customer_id:
            qs = qs.filter(customer_id=customer_id)
        elif project_id:
            qs = qs.filter(customer__project_id=project_id)
            
        # Overall Totals (Cards)
        total_stats = qs.values('bill_type').annotate(total=Sum('amount_paid'))
        
        result = {
            'rent_total': 0,
            'property_total': 0,
            'total_income': 0,
            'trend': {'dates': [], 'rent': [], 'property': []}
        }
        
        for item in total_stats:
            val = item['total'] or 0
            if item['bill_type'] == 'rent':
                result['rent_total'] = val
            elif item['bill_type'] == 'property':
                result['property_total'] = val
                
        result['total_income'] = result['rent_total'] + result['property_total']
        
        # Monthly Trend
        trend_qs = qs.annotate(month=TruncMonth('payment_date')).values('month', 'bill_type').annotate(total=Sum('amount_paid')).order_by('month')
        
        # Process trend data
        # We need a unified list of months. 
        # A simple approach: Iterate and build a dict first: { '2023-01': {'rent': 0, 'prop': 0} }
        trend_map = {}
        for item in trend_qs:
            if not item['month']: continue
            m_str = item['month'].strftime('%Y-%m')
            if m_str not in trend_map:
                trend_map[m_str] = {'rent': 0, 'property': 0}
            
            val = item['total'] or 0
            if item['bill_type'] == 'rent':
                trend_map[m_str]['rent'] += val
            elif item['bill_type'] == 'property':
                trend_map[m_str]['property'] += val
                
        # Sort by date and fill arrays
        sorted_months = sorted(trend_map.keys())
        result['trend']['dates'] = sorted_months
        result['trend']['rent'] = [trend_map[m]['rent'] for m in sorted_months]
        result['trend']['property'] = [trend_map[m]['property'] for m in sorted_months]
        
        return response.Response(result)

    @decorators.action(detail=False, methods=['get'])
    def forecast(self, request):
        """
        Forecast future income based on active contracts.
        Params: months (default 6), customer_id, project_id
        """
        from django.utils import timezone
        import datetime
        from dateutil.relativedelta import relativedelta
        from .models import Customer
        
        try:
            months = int(request.query_params.get('months', 6))
        except:
            months = 6
            
        customer_id = request.query_params.get('customer_id')
        project_id = request.query_params.get('project_id')
        
        # Active contracts
        customers = Customer.objects.filter(status='active', contract_end__gte=timezone.now().date())
        
        if customer_id:
            customers = customers.filter(id=customer_id)
        elif project_id:
             customers = customers.filter(project_id=project_id)
            
        forecast_rent = 0
        forecast_property = 0
        
        today = timezone.now().date()
        target_date = today + relativedelta(months=months)
        
        for cust in customers:
            # Determine effective end date (min of contract end or forecast horizon)
            effective_end = min(cust.contract_end, target_date)
            
            if effective_end <= today:
                continue
                
            # Calculate months remaining
            # Simplistic calculation: (diff.days / 30) or relativedelta
            # A more precise way: count how many payment cycles fall in this period.
            # For estimation, we can check how many months overlap.
            
            # Simple assumption: Pro-rata or full months? 
            # Let's use simplified logic: (Effective End - Today).days / 30 * Monthly Rent
            
            delta = relativedelta(effective_end, today)
            months_diff = delta.years * 12 + delta.months + (delta.days / 30.0)
            
            # Ensure non-negative
            if months_diff < 0: months_diff = 0
            
            rent = float(cust.monthly_rent) if cust.monthly_rent else 0
            prop = float(cust.monthly_property_fee) if cust.monthly_property_fee else 0
            
            forecast_rent += rent * months_diff
            forecast_property += prop * months_diff
            
        return response.Response({
            'months': months,
            'forecast_rent': round(forecast_rent, 2),
            'forecast_property': round(forecast_property, 2),
            'total_forecast': round(forecast_rent + forecast_property, 2)
        })

    @decorators.action(detail=False, methods=['get'])
    def export_analysis(self, request):
        """
        Export historical analysis detailed data to CSV.
        Params: start_date, end_date, customer_id, project_id
        """
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        customer_id = request.query_params.get('customer_id')
        project_id = request.query_params.get('project_id')
        
        # Base query: Paid bills
        qs = Bill.objects.filter(status='paid', payment_date__isnull=False)
        
        if start_date:
            qs = qs.filter(payment_date__date__gte=start_date)
        if end_date:
            qs = qs.filter(payment_date__date__lte=end_date)
            
        if customer_id:
            qs = qs.filter(customer_id=customer_id)
        elif project_id:
            qs = qs.filter(customer__project_id=project_id)
            
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="analysis_report.csv"'
        
        # Add BOM for Excel Chinese support
        response.write(u'\ufeff'.encode('utf8'))
        writer = csv.writer(response)
        
        writer.writerow(['Project', 'Customer', 'Shop No.', 'Type', 'Amount Paid', 'Period', 'Payment Date'])
        
        for bill in qs:
            project_name = bill.customer.project.name if bill.customer.project else '-'
            type_label = 'Rent' if bill.bill_type == 'rent' else 'Property Fee'
            period_str = f"{bill.period_start} ~ {bill.period_end}"
            pay_date = bill.payment_date.strftime('%Y-%m-%d') if bill.payment_date else '-'
            
            writer.writerow([
                project_name,
                bill.customer.name,
                bill.customer.shop_number or '-',
                type_label,
                bill.amount_paid,
                period_str,
                pay_date
            ])
            
        return response

    @decorators.action(detail=False, methods=['get'])
    def export_forecast(self, request):
        """
        Export forecast data per customer to CSV.
        Params: months, customer_id, project_id
        """
        from django.utils import timezone
        from dateutil.relativedelta import relativedelta
        from .models import Customer
        
        try:
            months = int(request.query_params.get('months', 6))
        except:
            months = 6
            
        customer_id = request.query_params.get('customer_id')
        project_id = request.query_params.get('project_id')
        
        customers = Customer.objects.filter(status='active', contract_end__gte=timezone.now().date())
        
        if customer_id:
            customers = customers.filter(id=customer_id)
        elif project_id:
             customers = customers.filter(project_id=project_id)
             
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="forecast_report.csv"'
        response.write(u'\ufeff'.encode('utf8'))
        
        writer = csv.writer(response)
        writer.writerow([
            'Project', 'Customer', 'Contract End', 'Remaining Months', 
            'Monthly Rent', 'Monthly Property', 
            'Forecast Rent', 'Forecast Property', 'Total Forecast'
        ])
        
        today = timezone.now().date()
        target_date = today + relativedelta(months=months)
        
        for cust in customers:
            effective_end = min(cust.contract_end, target_date)
            if effective_end <= today:
                continue
                
            delta = relativedelta(effective_end, today)
            months_diff = delta.years * 12 + delta.months + (delta.days / 30.0)
            if months_diff < 0: months_diff = 0
            
            rent = float(cust.monthly_rent) if cust.monthly_rent else 0
            prop = float(cust.monthly_property_fee) if cust.monthly_property_fee else 0
            
            f_rent = rent * months_diff
            f_prop = prop * months_diff
            total = f_rent + f_prop
            
            project_name = cust.project.name if cust.project else '-'
            
            writer.writerow([
                project_name,
                cust.name,
                cust.contract_end,
                round(months_diff, 1),
                cust.monthly_rent,
                cust.monthly_property_fee,
                round(f_rent, 2),
                round(f_prop, 2),
                round(total, 2)
            ])
            
        return response
