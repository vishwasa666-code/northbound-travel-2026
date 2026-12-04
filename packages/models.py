from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from django.templatetags.static import static
from .photos import bundled_photo, fallback_photo
class Destination(models.Model):
 name=models.CharField(max_length=120)
 country=models.CharField(max_length=100,default='India')
 description=models.TextField(blank=True)
 image_url=models.URLField(blank=True, verbose_name='Manual image URL',
                           help_text='Optional. Used when no photo is uploaded.')
 image=models.ImageField(upload_to='places/',blank=True,verbose_name='Upload photo')
 automatic_image_url=models.URLField(max_length=500,blank=True,editable=False)
 automatic_image_source=models.URLField(blank=True,editable=False)

 class Meta:
  verbose_name='Place'
  verbose_name_plural='Places'

 @property
 def photo_url(self):
  if self.image:
   return self.image.url
  if self.image_url:
   return self.image_url
  bundled = bundled_photo(self.name, self.country)
  if bundled:
   return static(f'img/{bundled}')
  return self.automatic_image_url or fallback_photo()

 @property
 def photo_source(self):
  if not (self.image or self.image_url or bundled_photo(self.name, self.country)):
   return self.automatic_image_source
  return ''

 def __str__(self):return f'{self.name}, {self.country}'
class TourPackage(models.Model):
 destination=models.ForeignKey(Destination,on_delete=models.PROTECT,related_name='packages')
 title=models.CharField(max_length=180)
 summary=models.TextField()
 duration_days=models.PositiveSmallIntegerField()
 price=models.DecimalField(max_digits=10,decimal_places=2)
 available_slots=models.PositiveIntegerField(default=20)
 featured=models.BooleanField(default=False)
 active=models.BooleanField(default=True)
 @property
 def photo_url(self):
  return self.destination.photo_url

 @property
 def photo_source(self):
  return self.destination.photo_source

 @property
 def place(self):
  return str(self.destination)

 def __str__(self):return self.title
class Itinerary(models.Model):
 package=models.ForeignKey(TourPackage,on_delete=models.CASCADE,related_name='itinerary')
 day=models.PositiveSmallIntegerField()
 title=models.CharField(max_length=150)
 details=models.TextField()
 class Meta:ordering=['day'];unique_together=[('package','day')]
 def __str__(self):return f'{self.package.title} — Day {self.day}'
class PackageBooking(models.Model):
 STATUS=[('pending','Pending'),('confirmed','Confirmed'),('cancelled','Cancelled')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='package_bookings')
 package=models.ForeignKey(TourPackage,on_delete=models.PROTECT)
 departure_date=models.DateField()
 guests=models.PositiveSmallIntegerField(default=1,validators=[MinValueValidator(1)])
 total_price=models.DecimalField(max_digits=12,decimal_places=2)
 status=models.CharField(max_length=12,choices=STATUS,default='pending')
 created_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return f'PKG-{self.pk or "new"}'
