from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
class Airline(models.Model):
 name=models.CharField(max_length=100)
 code=models.CharField(max_length=5,unique=True)
 def __str__(self):return self.name
class Flight(models.Model):
 airline=models.ForeignKey(Airline,on_delete=models.PROTECT)
 flight_number=models.CharField(max_length=15)
 origin=models.CharField(max_length=100)
 destination=models.CharField(max_length=100)
 departure=models.DateTimeField()
 arrival=models.DateTimeField()
 seats_available=models.PositiveIntegerField(default=30)
 price=models.DecimalField(max_digits=10,decimal_places=2)
 def __str__(self):return f'{self.flight_number}: {self.origin} to {self.destination}'
class TransitDetail(models.Model):
 flight=models.ForeignKey(Flight,on_delete=models.CASCADE,related_name='transits')
 airport=models.CharField(max_length=150)
 layover_minutes=models.PositiveIntegerField()
 notes=models.CharField(max_length=255,blank=True)
 def __str__(self):return self.airport
class FlightBooking(models.Model):
 STATUS=[('pending','Pending'),('confirmed','Confirmed'),('cancelled','Cancelled')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='flight_bookings')
 flight=models.ForeignKey(Flight,on_delete=models.PROTECT)
 passengers=models.PositiveSmallIntegerField(default=1,validators=[MinValueValidator(1)])
 total_price=models.DecimalField(max_digits=12,decimal_places=2)
 status=models.CharField(max_length=12,choices=STATUS,default='pending')
 created_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return f'FLT-{self.pk or "new"}'
