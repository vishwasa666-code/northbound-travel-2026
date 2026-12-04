from django.contrib import admin
from .models import Hotel, Room, RoomAvailability, HotelBooking
admin.site.register(Hotel)
admin.site.register(Room)
admin.site.register(RoomAvailability)
admin.site.register(HotelBooking)
