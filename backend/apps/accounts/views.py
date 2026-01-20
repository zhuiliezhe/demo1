from rest_framework import viewsets, permissions, decorators, response
from .models import User
from .serializers import UserSerializer

from rest_framework_simplejwt.views import TokenObtainPairView
import logging

logger = logging.getLogger(__name__)

class DebugTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        logger.info(f"--- Login attempt for user: {request.data.get('username')} ---")
        try:
            return super().post(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Login Error: {str(e)}", exc_info=True)
            return response.Response({"error": str(e)}, status=500)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.role == 'admin':
            return User.objects.all()
        return User.objects.filter(id=user.id)

    @decorators.action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return response.Response(serializer.data)

class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    from django.contrib.auth.models import Permission
    queryset = Permission.objects.all().select_related('content_type')
    from .serializers import PermissionSerializer
    serializer_class = PermissionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    # Optional: Filter to only relevant apps (business, accounts, etc) if needed
    # for now return all
