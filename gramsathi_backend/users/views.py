"""Users app — views (thin controllers)."""
from rest_framework import status
from rest_framework.decorators import api_view
from gramsathi.utils import success_response, error_response
from .serializers import VillagerCreateSerializer, VillagerSerializer
from .models import Villager


@api_view(['GET'])
def list_villagers(request):
    """List all registered villagers (admin use)."""
    villagers = Villager.objects.all()
    serializer = VillagerSerializer(villagers, many=True)
    return success_response(data=serializer.data, message="Villagers retrieved.")
