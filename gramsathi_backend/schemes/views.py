"""Schemes — thin views."""
from rest_framework.decorators import api_view, throttle_classes, permission_classes, authentication_classes
import traceback
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.permissions import AllowAny
from gramsathi.utils import success_response, error_response
from .models import Scheme
from .serializers import SchemeSerializer

# NOTE: rag_service is imported lazily inside ask_scheme_bot to prevent
# Django from crashing at startup when langchain/pgvector aren't available.


class RagApiThrottle(ScopedRateThrottle):
    scope = 'rag_api'


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def list_schemes(request):
    """List all active government schemes (public endpoint)."""
    schemes = Scheme.objects.filter(is_active=True)
    serializer = SchemeSerializer(schemes, many=True)
    return success_response(data=serializer.data, message="Schemes retrieved.")


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([RagApiThrottle])
def ask_scheme_bot(request):
    """Query the RAG system for scheme information."""
    query = request.data.get('query')
    if not query:
        return error_response(message="Please provide a query.")

    try:
        # Lazy import: only load RAG dependencies when this endpoint is actually called
        from .rag_service import query_schemes
        answer = query_schemes(query)
        return success_response(data={"answer": answer}, message="Answer retrieved successfully.")
    except ImportError:
        return error_response(
            message="AI service is unavailable. Please ensure Ollama and langchain packages are installed.",
        )
    except Exception as e:
        print(traceback.format_exc())
        return error_response(message=str(e))


@api_view(['POST'])
@permission_classes([AllowAny])  # Should ideally be IsAdminUser in prod
def generate_ai_rejection(request):
    """Generate a compassionate AI rejection explanation."""
    name = request.data.get('name')
    scheme = request.data.get('scheme')
    reason = request.data.get('reason')
    actual = request.data.get('actual')
    limit = request.data.get('limit')

    if not all([name, scheme, reason, actual, limit]):
        return error_response(message="Missing required data for AI generation.")

    try:
        from .rag_service import generate_rejection_explanation
        explanation = generate_rejection_explanation(name, scheme, reason, actual, limit)
        return success_response(data={"explanation": explanation}, message="AI explanation generated.")
    except Exception as e:
        print(traceback.format_exc())
        return error_response(message=str(e))

