from datetime import timedelta
from django.template.response import TemplateResponse as render
from django.shortcuts import render,get_object_or_404,redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from .models import Hotel,Room,HotelBooking,RoomAvailability
from .forms import HotelBookingForm
def index(request):return render(request,'catalog/list.html',{'title':'Places to stay','subtitle':'Find comfortable stays for every part of your journey.','items':Hotel.objects.prefetch_related('rooms').order_by('name'),'kind':'hotel'})
def detail(request,pk):return render(request,'catalog/detail.html',{'item':get_object_or_404(Hotel.objects.prefetch_related('rooms'),pk=pk),'kind':'hotel'})
@login_required
def book(request,pk):
 room=get_object_or_404(Room.objects.select_related('hotel'),pk=pk)
 form=HotelBookingForm(request.POST or None)
 if request.method=='POST' and form.is_valid():
  a=form.cleaned_data['check_in'];b=form.cleaned_data['check_out'];guests=form.cleaned_data['guests']
  if guests>room.capacity:form.add_error('guests','This room cannot accommodate that many guests.')
  else:
   with transaction.atomic():
    locked=Room.objects.select_for_update().get(pk=room.pk)
    dates=[a+timedelta(days=i) for i in range((b-a).days)]
    unavailable=False
    for day in dates:
     override=RoomAvailability.objects.filter(room=locked,date=day).first()
     capacity=override.rooms_available if override else locked.inventory
     occupied=HotelBooking.objects.filter(room=locked,status__in=['pending','confirmed'],check_in__lte=day,check_out__gt=day).count()
     if occupied>=capacity:unavailable=True;break
    if unavailable:form.add_error(None,'No rooms available for the selected dates.')
    else:
     booking=form.save(commit=False);booking.user=request.user;booking.room=locked;booking.total_price=locked.nightly_rate*len(dates);booking.save();messages.success(request,'Hotel booking requested. Payment is not yet collected.');return redirect('dashboard')
 return render(request,'core/form.html',{'form':form,'title':'Reserve a room','subtitle':str(room),'button':'Request booking'})
