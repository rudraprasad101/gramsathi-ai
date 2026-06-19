from django.urls import path
from . import views

urlpatterns = [
    path('schemes/', views.list_schemes, name='list-schemes'),
    path('schemes/ask/', views.ask_scheme_bot, name='ask-bot'),
    path('schemes/generate-ai-rejection/', views.generate_ai_rejection, name='ai-rejection'),
]
