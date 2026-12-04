from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from packages.models import Destination,TourPackage,Itinerary
from flights.models import Airline,Flight,TransitDetail
from hotels.models import Hotel,Room,RoomAvailability
from visas.models import VisaRequirement
class Command(BaseCommand):
 help='Create demonstration travel listings (idempotent).'
 def handle(self,*args,**options):
  destinations=[('Coorg','India','Misty hills, coffee estates and slow mornings.',4,'Coorg: Into the Highlands',14900),('Jaipur','India','Palaces, craft traditions and a richly layered city.',3,'The Jaipur Edit',11900),('Bali','Indonesia','Rice terraces, temples and coastal escapes.',6,'Bali, Beyond the Ordinary',42900),('Manali','India','Mountain air and winding trails in the Himalayas.',5,'A Himalayan Pause',22900),('Goa','India','Unhurried beaches and old-world lanes.',4,'The Goa Weekender',15900),('Udaipur','India','Lakeside views and regal architecture.',3,'Lakes of Udaipur',13900)]
  for city,country,summary,days,title,price in destinations:
   dest,_=Destination.objects.get_or_create(name=city,country=country,defaults={'description':summary})
   package,_=TourPackage.objects.get_or_create(title=title,defaults={'destination':dest,'summary':summary+' Enjoy a carefully planned route with time to explore at your own pace.','duration_days':days,'price':Decimal(price),'featured':True})
   for day in range(1,days+1):Itinerary.objects.get_or_create(package=package,day=day,defaults={'title':('Arrival and orientation' if day==1 else 'Local exploration' if day<days else 'Departure'),'details':'Explore the destination with flexible time for sights, food and rest.'})
  airline,_=Airline.objects.get_or_create(code='IN',defaults={'name':'Demo Airways'})
  for i,(origin,dest) in enumerate([('Bengaluru','Jaipur'),('Bengaluru','Goa'),('Delhi','Jaipur')]):
   departure=timezone.now()+timedelta(days=10+i,hours=3)
   Flight.objects.get_or_create(flight_number=f'DM10{i}',defaults={'airline':airline,'origin':origin,'destination':dest,'departure':departure,'arrival':departure+timedelta(hours=2,minutes=30),'price':Decimal(4200+i*1200)})
  for name,city,rate in [('The Cedar House','Coorg',4200),('Amber Courtyard','Jaipur',5600),('Coastal Retreat','Goa',4800)]:
   hotel,_=Hotel.objects.get_or_create(name=name,defaults={'city':city,'description':'A comfortable base for exploring the region, with thoughtfully designed rooms.'})
   Room.objects.get_or_create(hotel=hotel,room_type='Deluxe Double',defaults={'nightly_rate':Decimal(rate),'capacity':2,'inventory':6})
  for country,fee,docs in [('Indonesia',3500,'Valid passport, photograph, travel itinerary, proof of accommodation.'),('Thailand',2500,'Valid passport, photograph, return tickets, financial proof.'),('United Arab Emirates',6500,'Passport copy, photograph, travel dates, accommodation details.')]:
   VisaRequirement.objects.get_or_create(country=country,visa_type='Tourist',defaults={'fee':Decimal(fee),'documents_needed':docs,'processing_days':12})
  self.stdout.write(self.style.SUCCESS('Demo destinations, packages, flights, hotels and visa requirements are ready.'))
