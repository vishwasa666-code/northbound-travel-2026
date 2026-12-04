from django.urls import path
from . import views
urlpatterns=[path('files/<path:name>/',views.download,name='visa_download'),path('',views.index,name='visa_list'),path('apply/',views.apply,name='visa_apply'),path('<int:pk>/',views.detail,name='visa_detail')]
