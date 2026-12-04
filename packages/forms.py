from django import forms
from django.utils import timezone
from .models import PackageBooking
class PackageBookingForm(forms.ModelForm):
 class Meta:
  model=PackageBooking
  fields=['departure_date','guests']
  widgets={'departure_date':forms.DateInput(attrs={'type':'date'})}
 def clean_departure_date(self):
  d=self.cleaned_data['departure_date']
  if d<timezone.localdate():raise forms.ValidationError('Select a future departure date.')
  return d
