"""AuditLog views — admin-only access."""
from rest_framework.decorators import api_view, permission_classes
from gramsathi.permissions import IsAdminUser
from gramsathi.utils import success_response
from .models import AuditLog
from .serializers import AuditLogSerializer


@api_view(['GET'])
@permission_classes([IsAdminUser])
def list_audit_logs(request):
    """
    GET /api/admin/audit-logs/
    Admin-only — view the complete audit trail.
    Optional filter: ?application_id=123
    """
    qs = AuditLog.objects.select_related(
        'application', 'application__villager'
    ).all()

    # Optional filter by application
    app_id = request.query_params.get('application_id')
    if app_id:
        qs = qs.filter(application_id=app_id)

    serializer = AuditLogSerializer(qs[:100], many=True)  # Cap at 100
    return success_response(
        data=serializer.data,
        message=f"Retrieved {len(serializer.data)} audit log entries."
    )
