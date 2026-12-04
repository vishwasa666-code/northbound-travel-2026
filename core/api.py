from copy import copy

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import AnonymousUser
from django.db import transaction
from django.db.models import F, Q
from django.http import QueryDict
from django.middleware.csrf import get_token
from django.template.response import TemplateResponse
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import generics, serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.forms import ConsentRegisterForm
from core.management.commands.setup_roles import DEPARTMENTS
from core.models import PrivacyRequest
from flights import models as fl, views as flight_views
from flights.search import search_flights
from hotels import models as ht, views as hotel_views
from packages import models as pkg, views as package_views
from visas import models as visa, views as visa_views


def allowed(user, department):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=DEPARTMENTS[department][0]).exists()
    )


CATALOG = {
    'packages': (pkg.TourPackage, ('id', 'title', 'summary', 'price', 'duration_days', 'available_slots', 'place', 'photo_url', 'photo_source')),
    'flights': (fl.Flight, ('id', 'flight_number', 'origin', 'destination', 'departure', 'arrival', 'price', 'seats_available', 'airline_name', 'stop_count')),
    'hotels': (ht.Hotel, ('id', 'name', 'city', 'country', 'description', 'rating')),
    'visas': (visa.VisaRequirement, ('id', 'country', 'visa_type', 'processing_days', 'fee', 'documents_needed')),
}
BOOKINGS = {
    'packages': (pkg.PackageBooking, ('id', 'package', 'departure_date', 'guests', 'total_price', 'status', 'created_at')),
    'flights': (fl.FlightBooking, ('id', 'flight', 'passengers', 'total_price', 'status', 'created_at')),
    'hotels': (ht.HotelBooking, ('id', 'room', 'check_in', 'check_out', 'guests', 'total_price', 'status', 'created_at')),
    'visas': (visa.VisaApplication, ('id', 'requirement', 'applicant_name', 'intended_travel_date', 'status', 'created_at')),
}


def serializer_for(model, fields):
    class RecordSerializer(serializers.ModelSerializer):
        if model is fl.Flight:
            airline_name = serializers.CharField(source='airline.name', read_only=True)
            stop_count = serializers.IntegerField(source='transits.count', read_only=True)
        class Meta:
            pass
    RecordSerializer.Meta.model = model
    RecordSerializer.Meta.fields = fields
    return RecordSerializer


def model_spec(mapping, department):
    try:
        return mapping[department]
    except KeyError as error:
        raise NotFound('Unknown department.') from error


class Catalog(generics.ListAPIView):
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        return serializer_for(*model_spec(CATALOG, self.kwargs['department']))

    def get_queryset(self):
        department = self.kwargs['department']
        model, _ = model_spec(CATALOG, department)
        records = model.objects.order_by('pk')
        search = self.request.query_params.get('q', '').strip()[:100]
        if department == 'packages':
            records = records.filter(active=True).select_related('destination').order_by('-featured', 'pk')
            if search:
                records = records.filter(Q(title__icontains=search) | Q(destination__name__icontains=search) | Q(destination__country__icontains=search))
        elif department == 'flights':
            records = records.filter(departure__gte=timezone.now()).select_related('airline').prefetch_related('transits')
            if 'pk' not in self.kwargs:
                records = search_flights(records, self.request.query_params)
            if search:
                records = records.filter(Q(origin__icontains=search) | Q(destination__icontains=search) | Q(flight_number__icontains=search))
        elif search:
            records = records.filter((Q(name__icontains=search) | Q(city__icontains=search))
                if department == 'hotels' else Q(country__icontains=search))
        return records


class CatalogDetail(Catalog):
    def get(self, request, *args, **kwargs):
        record = generics.get_object_or_404(self.get_queryset(), pk=kwargs['pk'])
        data = dict(self.get_serializer(record).data)
        department = kwargs['department']
        nested = {
            'packages': ('itinerary', ('day', 'title', 'details')),
            'flights': ('transits', ('airport', 'layover_minutes', 'notes')),
            'hotels': ('rooms', ('id', 'room_type', 'capacity', 'nightly_rate', 'inventory')),
        }
        if department in nested:
            relation, fields = nested[department]
            data[relation] = list(getattr(record, relation).values(*fields))
        return Response(data)


@method_decorator(csrf_protect, name='dispatch')
class Session(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        user = request.user
        return Response({
            'csrf': get_token(request._request),
            'username': user.get_username(),
            'superuser': user.is_superuser,
            'departments': [key for key in DEPARTMENTS if allowed(user, key)],
            'privacy_contact': settings.PRIVACY_CONTACT,
        })

    def post(self, request):
        action = request.data.get('action')
        if action == 'register':
            form = ConsentRegisterForm(request.data)
            if not form.is_valid():
                raise ValidationError(form.errors)
            user = form.save()
            login(request._request, user)
            request.user = user
            return self.get(request)
        if action == 'login':
            user = authenticate(request._request, username=request.data.get('username'), password=request.data.get('password'))
            if user is None:
                raise ValidationError({'login': 'Incorrect username or password.'})
            login(request._request, user)
            request.user = user
            return self.get(request)
        if action == 'logout':
            logout(request._request)
            request.user = AnonymousUser()
            return self.get(request)
        raise ValidationError({'action': 'Choose register, login, or logout.'})


@api_view(['GET'])
def dashboard(request):
    results = {}
    for key, (model, fields) in BOOKINGS.items():
        records = model.objects.filter(user=request.user).order_by('-pk')
        results[key] = {'count': records.count(), 'recent': serializer_for(model, fields)(records[:10], many=True).data}
    return Response(results)


def run_form(request, view, **kwargs):
    django_request = copy(request._request)
    if isinstance(request.data, QueryDict):
        django_request.POST = request.data
    else:
        django_request.POST = QueryDict('', mutable=True)
        for key, value in request.data.items():
            django_request.POST[key] = str(value)
    django_request._files = request.FILES
    response = view(django_request, **kwargs)
    if isinstance(response, TemplateResponse):
        raise ValidationError(response.context_data['form'].errors)
    if response.status_code != 302:
        raise ValidationError('The form could not be submitted.')
    return Response({'submitted': True}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def submit(request, department, pk=None):
    if department == 'visas' and pk is None:
        return run_form(request, visa_views.apply)
    views = {'packages': package_views.book, 'flights': flight_views.book, 'hotels': hotel_views.book}
    if department not in views or pk is None:
        raise NotFound()
    return run_form(request, views[department], pk=pk)


@api_view(['GET', 'POST'])
def application(request, pk):
    item = generics.get_object_or_404(visa.VisaApplication, pk=pk, user=request.user)
    if request.method == 'POST':
        return run_form(request, visa_views.detail, pk=pk)
    result = dict(serializer_for(*BOOKINGS['visas'])(item).data)
    result['documents'] = [{'title': document.title, 'url': document.file.url} for document in item.documents.all()]
    result['history'] = list(item.history.values('status', 'note', 'changed_at'))
    return Response(result)


class Ledger(generics.ListAPIView):
    def get_serializer_class(self):
        return serializer_for(*model_spec(BOOKINGS, self.kwargs['department']))

    def get_queryset(self):
        department = self.kwargs['department']
        model, _ = model_spec(BOOKINGS, department)
        if not allowed(self.request.user, department):
            raise PermissionDenied()
        records = model.objects.order_by('-pk')
        state = self.request.query_params.get('status')
        return records.filter(status=state) if state else records


@api_view(['GET', 'PATCH'])
def ledger_record(request, department, pk):
    model, fields = model_spec(BOOKINGS, department)
    if not allowed(request.user, department):
        raise PermissionDenied()
    serialize = serializer_for(model, fields)
    if request.method == 'GET':
        return Response(serialize(generics.get_object_or_404(model, pk=pk)).data)
    transitions = (
        {'submitted': ['review'], 'review': ['approved', 'rejected']}
        if department == 'visas' else {'pending': ['confirmed', 'cancelled'], 'confirmed': ['cancelled']}
    )
    with transaction.atomic():
        item = generics.get_object_or_404(model.objects.select_for_update(), pk=pk)
        new = request.data.get('status')
        if new not in transitions.get(item.status, []):
            raise ValidationError({'status': 'Choose an allowed next status.'})
        if model.objects.filter(pk=pk, status=item.status).update(status=new) != 1:
            raise ValidationError({'status': 'The record changed. Refresh and try again.'})
        if department == 'visas':
            visa.VisaStatusHistory.objects.create(application=item, status=new, note='Updated by operations staff.')
        elif new == 'cancelled':
            if department == 'packages':
                pkg.TourPackage.objects.filter(pk=item.package_id).update(available_slots=F('available_slots') + item.guests)
            if department == 'flights':
                fl.Flight.objects.filter(pk=item.flight_id).update(seats_available=F('seats_available') + item.passengers)
        item.status = new
        AuditEvent.objects.create(actor=request.user, department=department, record_id=pk, action=new)
    return Response(serialize(item).data)


class PrivacySerializer(serializers.ModelSerializer):
    class Meta:
        model = PrivacyRequest
        fields = ['id', 'kind', 'details', 'status', 'response', 'created_at']
        read_only_fields = ['status', 'response', 'created_at']


class PrivacyRequests(generics.ListCreateAPIView):
    serializer_class = PrivacySerializer

    def get_queryset(self):
        return PrivacyRequest.objects.filter(user=self.request.user).order_by('-pk')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

from core.models import Wishlist, Feedback, AuditEvent

@api_view(['GET','POST'])
def wishlist(request):
    if request.method == 'POST':
        field = serializers.IntegerField(min_value=1)
        package_id = field.run_validation(request.data.get('package'))
        package = generics.get_object_or_404(pkg.TourPackage, pk=package_id, active=True)
        Wishlist.objects.get_or_create(user=request.user, package=package)
        return Response({'saved': True}, status=201)
    packages = pkg.TourPackage.objects.filter(wishlist__user=request.user).select_related('destination')
    return Response(serializer_for(*CATALOG['packages'])(packages,many=True).data)

@api_view(['DELETE'])
def wishlist_remove(request, pk):
    item = generics.get_object_or_404(Wishlist, user=request.user, package_id=pk)
    item.delete()
    return Response(status=204)

class FeedbackSerializer(serializers.ModelSerializer):
    rating = serializers.IntegerField(min_value=1,max_value=5)
    class Meta:
        model = Feedback
        fields = ['id','rating','message','created_at']
        read_only_fields = ['created_at']

class FeedbackAPI(generics.ListCreateAPIView):
    serializer_class = FeedbackSerializer
    def get_queryset(self):
        return Feedback.objects.filter(user=self.request.user).order_by('-pk')
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
