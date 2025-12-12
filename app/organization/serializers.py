from rest_framework import serializers

class CreateOrganizationSerializer(serializers.Serializer):
    organization_name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

class UpdateOrganizationSerializer(serializers.Serializer):
    organization_name = serializers.CharField(required=True)
    new_organization_name = serializers.CharField(required=True)
    email = serializers.EmailField(read_only=True, required=False) # Not used for update logic per se, but in payload?
    password = serializers.CharField(read_only=True, required=False) # Not used for update logic per se

class DeleteOrganizationSerializer(serializers.Serializer):
    organization_name = serializers.CharField()
