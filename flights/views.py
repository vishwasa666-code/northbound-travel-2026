from django.shortcuts import render,get_object_or_404,redirect
from django.template.response import TemplateResponse as render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from .models import Flight
from .forms import FlightBookingForm
from .search import search_flights
def index(request):
 return render(request,'catalog/flights.html',{'items':search_flights(Flight.objects.select_related('airline').prefetch_related('transits'),request.GET),'filters':request.GET})
def detail(request,pk):return render(request,'catalog/detail.html',{'item':get_object_or_404(Flight.objects.select_related('airline').prefetch_related('transits'),pk=pk),'kind':'flight'})
@login_required
def book(request,pk):
 item=get_object_or_404(Flight,pk=pk,departure__gte=timezone.now())
 form=FlightBookingForm(request.POST or None)
 if request.method=='POST' and form.is_valid():
  with transaction.atomic():
   updated=Flight.objects.filter(pk=item.pk,seats_available__gte=form.cleaned_data['passengers'],departure__gte=timezone.now()).update(seats_available=F('seats_available')-form.cleaned_data['passengers'])
   if not updated:form.add_error('passengers','Not enough seats remaining.')
   else:
    booking=form.save(commit=False);booking.user=request.user;booking.flight=item;booking.total_price=item.price*booking.passengers;booking.save();messages.success(request,'Flight booking requested. Payment is not yet collected.');return redirect('dashboard')
 return render(request,'core/form.html',{'form':form,'title':'Reserve flight seats','subtitle':str(item),'button':'Request booking'})
