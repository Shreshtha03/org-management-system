from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from .services import OrganizationService
from .serializers import (
    CreateOrganizationSerializer, 
    UpdateOrganizationSerializer, 
    DeleteOrganizationSerializer
)
import logging

logger = logging.getLogger(__name__)

class CreateOrganizationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CreateOrganizationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                org = OrganizationService.create_organization(
                    org_name=serializer.validated_data['organization_name'],
                    admin_email=serializer.validated_data['email'],
                    admin_password=serializer.validated_data['password']
                )
                return Response({
                    "message": "Organization created successfully",
                    "organization_name": org.organization_name,
                    "collection_name": org.collection_name
                }, status=status.HTTP_201_CREATED)
            except ValueError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                logger.error(f"Create Org Error: {e}")
                return Response({"error": "Internal Server Error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class GetOrganizationView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        org_name = request.query_params.get('organization_name')
        if not org_name:
            return Response({"error": "organization_name parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
            
        org = OrganizationService.get_organization(org_name)
        if org:
            return Response({
                "organization_name": org.organization_name,
                "collection_name": org.collection_name,
                "admin_email": org.admin_email,
                "created_at": org.created_at
            }, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Organization not found"}, status=status.HTTP_404_NOT_FOUND)

from utils.permissions import IsOrganizationAdmin

class UpdateOrganizationView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizationAdmin]

    def put(self, request):
        serializer = UpdateOrganizationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                # current_user is the admin attached to request by JWTAuthentication
                org = OrganizationService.update_organization(
                    old_name=serializer.validated_data['organization_name'],
                    new_name=serializer.validated_data['new_organization_name'],
                    admin_user=request.user
                )
                return Response({
                    "message": "Organization updated successfully",
                    "organization_name": org.organization_name,
                    "collection_name": org.collection_name
                }, status=status.HTTP_200_OK)
            except PermissionError as e:
                return Response({"error": str(e)}, status=status.HTTP_403_FORBIDDEN)
            except ValueError as e:
                 return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                logger.error(f"Update Org Error: {e}")
                return Response({"error": "Internal Server Error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DeleteOrganizationView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizationAdmin]

    def delete(self, request):
        serializer = DeleteOrganizationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                OrganizationService.delete_organization(
                    org_name=serializer.validated_data['organization_name'],
                    admin_user=request.user
                )
                return Response({"message": "Organization deleted successfully"}, status=status.HTTP_200_OK)
            except PermissionError as e:
                return Response({"error": str(e)}, status=status.HTTP_403_FORBIDDEN)
            except ValueError as e:
                 return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                logger.error(f"Delete Org Error: {e}")
                return Response({"error": "Internal Server Error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
