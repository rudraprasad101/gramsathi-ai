from django.urls import path
from . import views

urlpatterns = [
    path('admin/audit-logs/', views.list_audit_logs, name='list-audit-logs'),
]
