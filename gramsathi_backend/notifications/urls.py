from django.urls import path
from . import views

urlpatterns = [
    path('notifications/<str:phone>/', views.list_notifications_by_phone, name='notifications-by-phone'),
    path('notifications/<str:phone>/unread-count/', views.unread_count, name='unread-count'),
    path('notifications/<int:pk>/read/', views.mark_notification_read, name='mark-notification-read'),
    path('admin/notifications/', views.list_all_notifications, name='admin-notifications'),
]
