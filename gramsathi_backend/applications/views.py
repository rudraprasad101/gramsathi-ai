"""
Application Views (Thin Controllers)
=====================================
All business logic is in services.py — views only handle:
- HTTP request parsing
- Permission checks
- Calling services
- Returning standardized responses
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework import status
from django.db.models import Q

from gramsathi.utils import success_response, error_response
from gramsathi.permissions import IsAdminUser
from .serializers import (
    ApplicationCreateSerializer,
    ApplicationListSerializer,
    ApplicationStatusUpdateSerializer,
)
from .services import (
    get_application_by_tracking_id,
    get_applications_by_phone,
    update_application_status,
)
from .models import Application


@api_view(['POST'])
@permission_classes([AllowAny])
def apply(request):
    """
    POST /api/apply/
    Public endpoint — Sathi submits an application for a villager.
    Aadhaar is hashed at serializer level.
    """
    serializer = ApplicationCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response(
            message="Validation failed. Please check your input.",
            errors=serializer.errors,
        )

    application = serializer.save()

    return success_response(
        data={
            "tracking_id": str(application.tracking_id),
            "status": application.status,
            "scheme": application.scheme.name,
            "villager": application.villager.name,
        },
        message="Application submitted successfully! Save your tracking ID.",
        status_code=status.HTTP_201_CREATED,
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def track_status(request, tracking_id):
    """
    GET /api/status/<tracking_id>/
    Public endpoint — villager tracks their application status.
    """
    application = get_application_by_tracking_id(tracking_id)
    if not application:
        return error_response(
            message="Application not found. Please check your tracking ID.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return success_response(
        data={
            "tracking_id": str(application.tracking_id),
            "villager_name": application.villager.name,
            "villager_phone": application.villager.phone,
            "scheme_name": application.scheme.name,
            "status": application.status,
            "remarks": application.remarks,
            "created_at": application.created_at.isoformat(),
            "updated_at": application.updated_at.isoformat(),
        },
        message="Application status retrieved.",
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def track_by_phone(request, phone):
    """
    GET /api/status/phone/<phone>/
    Public endpoint — look up all applications by phone number.
    """
    applications = get_applications_by_phone(phone)
    if not applications.exists():
        return error_response(
            message="No applications found for this phone number.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    serializer = ApplicationListSerializer(applications, many=True)
    return success_response(
        data=serializer.data,
        message=f"Found {applications.count()} application(s).",
    )


@api_view(['PUT'])
@permission_classes([IsAdminUser])
def admin_update_status(request, pk):
    """
    PUT /api/admin/update-status/<id>/
    Admin-only — update application status (triggers audit log + notification).
    """
    try:
        application = Application.objects.select_related('villager', 'scheme').get(pk=pk)
    except Application.DoesNotExist:
        return error_response(
            message="Application not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    serializer = ApplicationStatusUpdateSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response(
            message="Invalid status update.",
            errors=serializer.errors,
        )

    new_status = serializer.validated_data['status']
    remarks = serializer.validated_data.get('remarks', '')

    application, old_status = update_application_status(
        application=application,
        new_status=new_status,
        remarks=remarks,
        admin_user=request.user.username,
    )

    return success_response(
        data={
            "id": application.id,
            "tracking_id": str(application.tracking_id),
            "old_status": old_status,
            "new_status": application.status,
            "remarks": application.remarks,
        },
        message=f"Status updated: {old_status} → {application.status}",
    )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_list_applications(request):
    """
    GET /api/admin/applications/
    Admin-only — list all applications with filtering, search, and pagination.
    Query params: ?status=Pending&search=name_or_phone&page=1
    """
    qs = Application.objects.select_related('villager', 'scheme').all()

    # Filter by status
    status_filter = request.query_params.get('status')
    if status_filter in ['Pending', 'Approved', 'Rejected']:
        qs = qs.filter(status=status_filter)

    # Search by name, phone, or tracking ID
    search = request.query_params.get('search')
    if search:
        qs = qs.filter(
            Q(villager__name__icontains=search) |
            Q(villager__phone__icontains=search) |
            Q(tracking_id__icontains=search)
        )

    # Pagination is handled by DRF's global pagination settings
    from rest_framework.pagination import PageNumberPagination
    paginator = PageNumberPagination()
    paginator.page_size = int(request.query_params.get('page_size', 10))
    page = paginator.paginate_queryset(qs, request)

    serializer = ApplicationListSerializer(page, many=True)

    return paginator.get_paginated_response({
        "status": "success",
        "data": serializer.data,
        "message": f"Retrieved {len(serializer.data)} applications.",
    })
