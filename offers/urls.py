from django.urls import path
from . import views

app_name = 'offers'

urlpatterns = [
    path('', views.offer_list, name='list'),
    path('create/', views.offer_create, name='create'),
    path('<int:offer_id>/edit/', views.offer_update, name='update'),
    path('<int:offer_id>/archive/', views.offer_archive, name='archive'),
    path('<int:offer_id>/', views.offer_details, name='detail')
]
