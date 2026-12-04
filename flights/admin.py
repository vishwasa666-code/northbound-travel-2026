from django.contrib import admin
from .models import Airline, Flight, TransitDetail, FlightBooking
admin.site.register(Airline)
admin.site.register(Flight)
admin.site.register(TransitDetail)
admin.site.register(FlightBooking)
