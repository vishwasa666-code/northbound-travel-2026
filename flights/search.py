from django.utils.dateparse import parse_date
from django.utils import timezone

def search_flights(records, params):
    records = records.filter(departure__gte=timezone.now(), seats_available__gt=0)
    for field in ('origin', 'destination'):
        value = params.get(field, '').strip()[:100]
        if value:
            records = records.filter(**{field+'__icontains': value})
    try:
        date = parse_date(params.get('date', ''))
    except ValueError:
        date = None
    if date:
        records = records.filter(departure__date=date)
    try:
        passengers = max(1, min(9, int(params.get('passengers', 1))))
    except (TypeError, ValueError):
        passengers = 1
    records = records.filter(seats_available__gte=passengers)
    if params.get('stops') == 'direct':
        records = records.filter(transits__isnull=True)
    return records.order_by(*{'price': ('price','pk'), 'latest': ('-departure','pk')}.get(params.get('sort'), ('departure','pk')))
