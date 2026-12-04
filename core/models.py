from django.db import models
from django.conf import settings
class UserProfile(models.Model):
 user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='travel_profile')
 phone=models.CharField(max_length=20,blank=True)
 address=models.TextField(blank=True)
 terms_accepted_at=models.DateTimeField(null=True,blank=True)
 def __str__(self):return self.user.username
class Traveller(models.Model):
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='travellers')
 full_name=models.CharField(max_length=150)
 date_of_birth=models.DateField(null=True,blank=True)
 passport_number=models.CharField(max_length=30,blank=True)
 def __str__(self):return self.full_name
class Payment(models.Model):
 STATUS=[('pending','Pending'),('paid','Paid'),('failed','Failed'),('refunded','Refunded')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
 reference=models.CharField(max_length=30,unique=True)
 amount=models.DecimalField(max_digits=12,decimal_places=2)
 status=models.CharField(max_length=12,choices=STATUS,default='pending')
 created_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return self.reference


class PrivacyRequest(models.Model):
    KIND = [('access', 'Access'), ('correction', 'Correction'), ('erasure', 'Erasure'), ('grievance', 'Grievance')]
    STATUS = [('open', 'Open'), ('resolved', 'Resolved'), ('declined', 'Declined')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    kind = models.CharField(max_length=12, choices=KIND)
    details = models.TextField(blank=True, max_length=2000)
    status = models.CharField(max_length=12, choices=STATUS, default='open')
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Wishlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    package = models.ForeignKey('packages.TourPackage', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['user','package'], name='unique_user_package_wish')]

class Feedback(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    message = models.CharField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(rating__gte=1, rating__lte=5), name='feedback_rating_1_5')]

class AuditEvent(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    department = models.CharField(max_length=20)
    record_id = models.PositiveBigIntegerField()
    action = models.CharField(max_length=30)
    created_at = models.DateTimeField(auto_now_add=True)
