from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
class Hotel(models.Model):
 name=models.CharField(max_length=150)
 city=models.CharField(max_length=100)
 country=models.CharField(max_length=100,default='India')
 description=models.TextField(blank=True)
 rating=models.PositiveSmallIntegerField(default=3)
 image_url=models.URLField(blank=True)
 def __str__(self):return self.name
class Room(models.Model):
 hotel=models.ForeignKey(Hotel,on_delete=models.CASCADE,related_name='rooms')
 room_type=models.CharField(max_length=80)
 capacity=models.PositiveSmallIntegerField(default=2)
 nightly_rate=models.DecimalField(max_digits=10,decimal_places=2)
 inventory=models.PositiveIntegerField(default=5)
 def __str__(self):return f'{self.hotel.name} — {self.room_type}'
class RoomAvailability(models.Model):
 room=models.ForeignKey(Room,on_delete=models.CASCADE,related_name='availability')
 date=models.DateField()
 rooms_available=models.PositiveIntegerField(default=0)
 class Meta:unique_together=[('room','date')]
 def __str__(self):return f'{self.room} / {self.date}'
class HotelBooking(models.Model):
 STATUS=[('pending','Pending'),('confirmed','Confirmed'),('cancelled','Cancelled')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='hotel_bookings')
 room=models.ForeignKey(Room,on_delete=models.PROTECT)
 check_in=models.DateField()
 check_out=models.DateField()
 guests=models.PositiveSmallIntegerField(default=1,validators=[MinValueValidator(1)])
 total_price=models.DecimalField(max_digits=12,decimal_places=2)
 status=models.CharField(max_length=12,choices=STATUS,default='pending')
 created_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return f'HTL-{self.pk or "new"}'
