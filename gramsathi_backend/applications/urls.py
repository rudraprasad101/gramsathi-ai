from django.urls import path
from . import views

urlpatterns = [
    # Public endpoints
    path('apply/', views.apply, name='apply'),
    path('status/<uuid:tracking_id>/', views.track_status, name='track-status'),
    path('status/phone/<str:phone>/', views.track_by_phone, name='track-by-phone'),

    # Admin-only endpoints
    path('admin/update-status/<int:pk>/', views.admin_update_status, name='admin-update-status'),
    path('admin/applications/', views.admin_list_applications, name='admin-list-applications'),
]
