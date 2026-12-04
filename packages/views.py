from django.shortcuts import render,get_object_or_404,redirect
from django.template.response import TemplateResponse as render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import F, Q
from .models import TourPackage,PackageBooking
from .forms import PackageBookingForm

def index(request):
 qs=TourPackage.objects.filter(active=True).select_related('destination')
 q=request.GET.get('q','').strip()[:100]
 if q:qs=qs.filter(Q(title__icontains=q) | Q(destination__name__icontains=q) | Q(destination__country__icontains=q))
 return render(request,'catalog/list.html',{'title':'Curated journeys','subtitle':'Discover trips built around memorable places.','items':qs.order_by('-featured','pk'),'kind':'package','q':q})
def detail(request,pk):return render(request,'catalog/detail.html',{'item':get_object_or_404(TourPackage.objects.select_related('destination').prefetch_related('itinerary'),pk=pk,active=True),'kind':'package'})
@login_required
def book(request,pk):
 item=get_object_or_404(TourPackage,pk=pk,active=True)
 form=PackageBookingForm(request.POST or None)
 if request.method=='POST' and form.is_valid():
  with transaction.atomic():
   updated=TourPackage.objects.filter(pk=item.pk,available_slots__gte=form.cleaned_data['guests']).update(available_slots=F('available_slots')-form.cleaned_data['guests'])
   if not updated:form.add_error('guests','Not enough places remaining.')
   else:
    booking=form.save(commit=False);booking.user=request.user;booking.package=item;booking.total_price=item.price*booking.guests;booking.save();messages.success(request,'Package booking requested. Payment is not yet collected.');return redirect('dashboard')
 return render(request,'core/form.html',{'form':form,'title':'Reserve your package','subtitle':item.title,'button':'Request booking'})
