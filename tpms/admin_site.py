from django.contrib.admin import AdminSite
from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.urls import reverse
from django.utils.formats import number_format


class NorthboundAdminSite(AdminSite):
    site_header = 'Northbound Travel'
    site_url = 'http://127.0.0.1:5174/'
    site_title = 'Northbound Admin'
    index_title = 'Operations overview'
    index_template = 'admin/northbound_index.html'

    def index(self, request, extra_context=None):
        from packages.models import PackageBooking, Destination
        from flights.models import FlightBooking
        from hotels.models import HotelBooking
        from visas.models import VisaApplication
        from core.models import Payment
        context = dict(extra_context or {})
        # Global statistics are deliberately restricted to superusers.
        if request.user.is_superuser:
            bookings = [(PackageBooking, 'Packages'), (FlightBooking, 'Flights'), (HotelBooking, 'Hotels')]
            total = sum(model.objects.count() for model, _ in bookings)
            pending = sum(model.objects.filter(status='pending').count() for model, _ in bookings)
            paid = Payment.objects.filter(status='paid').aggregate(total=Sum('amount'))['total'] or 0
            context['metrics'] = [
                {'label': 'Total bookings', 'value': total, 'hint': 'Packages, flights and stays'},
                {'label': 'Pending bookings', 'value': pending, 'hint': 'Awaiting confirmation'},
                {'label': 'Paid payments', 'value': '₹' + number_format(paid, decimal_pos=2, force_grouping=True), 'hint': 'Paid records only'},
                {'label': 'Customers', 'value': get_user_model().objects.filter(is_staff=False).count(), 'hint': 'Non-staff accounts'},
            ]
            rows = []
            for model, label in bookings + [(VisaApplication, 'Visas')]:
                count = model.objects.count()
                context.setdefault('department_counts', []).append({'label': label, 'count': count})
                for record in model.objects.order_by('-created_at')[:5]:
                    rows.append({'reference': str(record), 'department': label, 'status': record.get_status_display(), 'date': record.created_at, 'url': reverse(f'admin:{model._meta.app_label}_{model._meta.model_name}_change', args=[record.pk])})
            context['recent_records'] = sorted(rows, key=lambda row: row['date'], reverse=True)[:8]
            context['places_count'] = Destination.objects.count()
        return super().index(request, extra_context=context)

