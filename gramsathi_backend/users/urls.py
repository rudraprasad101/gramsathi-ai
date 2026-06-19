from django.urls import path
from . import views

urlpatterns = [
    path('villagers/', views.list_villagers, name='list-villagers'),
]
