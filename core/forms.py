from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
class RegisterForm(UserCreationForm):
 email=forms.EmailField(required=True)
 first_name=forms.CharField(max_length=150,required=True)
 class Meta:
  model=User
  fields=['username','first_name','email','password1','password2']

class ConsentRegisterForm(RegisterForm):
    accept_terms = forms.BooleanField(label='I accept the Terms and Conditions and have read the Privacy Notice')

    def save(self, commit=True):
        from django.db import transaction
        from django.utils import timezone
        from .models import UserProfile

        if not commit:
            return super().save(commit=False)
        with transaction.atomic():
            user = super().save()
            UserProfile.objects.create(user=user, terms_accepted_at=timezone.now())
            return user
