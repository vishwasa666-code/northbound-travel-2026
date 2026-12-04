from django.db import models
from django.conf import settings
from .storage import VisaStorage
class VisaRequirement(models.Model):
 country=models.CharField(max_length=100)
 visa_type=models.CharField(max_length=100,default='Tourist')
 processing_days=models.PositiveIntegerField(default=15)
 fee=models.DecimalField(max_digits=10,decimal_places=2,default=0)
 documents_needed=models.TextField()
 def __str__(self):return f'{self.country} — {self.visa_type}'
class VisaApplication(models.Model):
 STATUS=[('draft','Draft'),('submitted','Submitted'),('review','Under review'),('approved','Approved'),('rejected','Rejected')]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='visa_applications')
 requirement=models.ForeignKey(VisaRequirement,on_delete=models.PROTECT)
 applicant_name=models.CharField(max_length=150)
 passport_number=models.CharField(max_length=30)
 intended_travel_date=models.DateField()
 status=models.CharField(max_length=12,choices=STATUS,default='submitted')
 created_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return f'VISA-{self.pk or "new"}'
class VisaDocument(models.Model):
 application=models.ForeignKey(VisaApplication,on_delete=models.CASCADE,related_name='documents')
 title=models.CharField(max_length=100)
 file=models.FileField(upload_to='visa_documents/',storage=VisaStorage())
 uploaded_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return self.title
class VisaStatusHistory(models.Model):
 application=models.ForeignKey(VisaApplication,on_delete=models.CASCADE,related_name='history')
 status=models.CharField(max_length=12,choices=VisaApplication.STATUS)
 note=models.TextField(blank=True)
 changed_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return f'{self.application}: {self.status}'
