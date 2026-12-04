from django.urls import path
from . import views
urlpatterns=[path('',views.index,name='package_list'),path('<int:pk>/',views.detail,name='package_detail'),path('<int:pk>/book/',views.book,name='package_book')]
