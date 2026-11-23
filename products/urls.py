
from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.product_list, name='list'),
    path('<slug:slug>/edit/', views.product_update, name='update',),
    path('<slug:slug>/', views.product_details, name='detail'),
]
