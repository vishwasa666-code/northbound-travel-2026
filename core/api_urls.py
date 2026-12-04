from django.urls import path
from . import api

urlpatterns = [
    path("wishlist/", api.wishlist),
    path("wishlist/<int:pk>/", api.wishlist_remove),
    path("feedback/", api.FeedbackAPI.as_view()),
    path('session/', api.Session.as_view()),
    path('dashboard/', api.dashboard),
    path('privacy/requests/', api.PrivacyRequests.as_view()),
    path('catalog/<slug:department>/', api.Catalog.as_view()),
    path('catalog/<slug:department>/<int:pk>/', api.CatalogDetail.as_view()),
    path('submit/<slug:department>/', api.submit),
    path('submit/<slug:department>/<int:pk>/', api.submit),
    path('applications/<int:pk>/', api.application),
    path('ops/<slug:department>/', api.Ledger.as_view()),
    path('ops/<slug:department>/<int:pk>/', api.ledger_record),
]
