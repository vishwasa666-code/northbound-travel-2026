from django.shortcuts import render,redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ConsentRegisterForm
from packages.models import TourPackage,PackageBooking
from flights.models import FlightBooking
from hotels.models import HotelBooking
from visas.models import VisaApplication

def home(request):
    from django.shortcuts import redirect
    from django.conf import settings
    if settings.DEBUG:
        return redirect('http://127.0.0.1:5174/')
    return render(request,'core/home.html',{'featured':TourPackage.objects.filter(active=True).select_related('destination').order_by('-featured','id')[:6]})
def register(request):
 if request.user.is_authenticated:return redirect('dashboard')
 form=ConsentRegisterForm(request.POST or None)
 if request.method=='POST' and form.is_valid():
  user=form.save();login(request,user);messages.success(request,'Account created successfully.');return redirect('dashboard')
 return render(request,'core/form.html',{'form':form,'title':'Create your account','subtitle':'Manage all your travel plans in one place.','button':'Create account'})
@login_required
def dashboard(request):
 return render(request,'core/dashboard.html',{'packages':PackageBooking.objects.filter(user=request.user).select_related('package').order_by('-created_at'),'flights':FlightBooking.objects.filter(user=request.user).select_related('flight').order_by('-created_at'),'hotels':HotelBooking.objects.filter(user=request.user).select_related('room__hotel').order_by('-created_at'),'visas':VisaApplication.objects.filter(user=request.user).select_related('requirement').order_by('-created_at')})


def csrf_failure(request, reason=''):
    return render(request, '403_csrf.html', status=403)
