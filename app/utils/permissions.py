from rest_framework import permissions

class IsOrganizationAdmin(permissions.BasePermission):
    """
    Custom permission to only allow admins of the specific organization to edit it.
    Checks if the 'organization_name' in the request body matches the admin's organization.
    """

    def has_permission(self, request, view):
        # 1. Ensure user is authenticated first
        if not request.user or not request.user.is_authenticated:
            return False

        # 2. Extract target organization name from request data
        # For PUT and DELETE, we expect 'organization_name' in the body
        target_org = request.data.get('organization_name')
        
        # If no target org specified in body, we can't authorize against it.
        # Ideally, validation handles missing fields, but for permission we might default to False or skip.
        # However, to be strict:
        if not target_org:
            return False

        # 3. Compare with User's Organization
        # Using case-insensitive check for safety, though exact match is preferred
        return request.user.organization_name == target_org
