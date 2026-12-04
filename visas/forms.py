from django import forms
from django.utils import timezone
from .models import VisaApplication,VisaDocument
class VisaApplicationForm(forms.ModelForm):
 class Meta:
  model=VisaApplication
  fields=['requirement','applicant_name','passport_number','intended_travel_date']
  widgets={'intended_travel_date':forms.DateInput(attrs={'type':'date'})}
 def clean_intended_travel_date(self):
  d=self.cleaned_data['intended_travel_date']
  if d<timezone.localdate():raise forms.ValidationError('Travel date cannot be in the past.')
  return d
class VisaDocumentForm(forms.ModelForm):
 class Meta:model=VisaDocument;fields=['title','file']
 def clean_file(self):
  f=self.cleaned_data['file']
  if f.size>5*1024*1024:raise forms.ValidationError('Maximum file size is 5 MB.')
  if not f.name.lower().endswith(('.pdf','.jpg','.jpeg','.png')):raise forms.ValidationError('Upload PDF, JPG or PNG.')
  return f
