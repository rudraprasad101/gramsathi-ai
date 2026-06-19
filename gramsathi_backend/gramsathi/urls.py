"""
GramSathi — Root URL Configuration
===================================
Routes all API traffic to the respective app URL files.
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # Django admin panel
    path('admin/', admin.site.urls),

    # JWT Authentication endpoints
    path('api/auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # App API routes
    path('api/', include('users.urls')),
    path('api/', include('schemes.urls')),
    path('api/', include('applications.urls')),
    path('api/', include('audit_logs.urls')),
    path('api/', include('notifications.urls')),
]
