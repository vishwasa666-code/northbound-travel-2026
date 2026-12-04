from django import forms
from django.utils import timezone
from .models import HotelBooking
class HotelBookingForm(forms.ModelForm):
 class Meta:
  model=HotelBooking
  fields=['check_in','check_out','guests']
  widgets={'check_in':forms.DateInput(attrs={'type':'date'}),'check_out':forms.DateInput(attrs={'type':'date'})}
 def clean(self):
  data=super().clean();a=data.get('check_in');b=data.get('check_out')
  if a and a<timezone.localdate():self.add_error('check_in','Check-in cannot be in the past.')
  if a and b and b<=a:self.add_error('check_out','Check-out must be after check-in.')
  return data
