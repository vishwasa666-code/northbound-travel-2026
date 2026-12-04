from django.urls import path
from . import views
urlpatterns=[path('',views.index,name='flight_list'),path('<int:pk>/',views.detail,name='flight_detail'),path('<int:pk>/book/',views.book,name='flight_book')]
