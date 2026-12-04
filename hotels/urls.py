from django.urls import path
from . import views
urlpatterns=[path('',views.index,name='hotel_list'),path('<int:pk>/',views.detail,name='hotel_detail'),path('rooms/<int:pk>/book/',views.book,name='hotel_book')]
