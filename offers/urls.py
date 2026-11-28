from django.urls import path
from . import views

app_name = 'offers'

urlpatterns = [
    path('', views.OfferListView.as_view(), name='list'),
    path('create/', views.OfferCreateView.as_view(), name='create'),
    path(
        '<int:offer_id>/edit/',
        views.OfferUpdateView.as_view(),
        name='update'
    ),
    path('<int:offer_id>/archive/', views.offer_archive, name='archive'),
    path('<int:offer_id>/', views.OfferDetailView.as_view(), name='detail')
]
