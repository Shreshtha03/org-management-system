import jwt
import datetime
from django.conf import settings
from rest_framework import authentication
from rest_framework import exceptions

class JWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None

        try:
            # Expected format: "Bearer <token>"
            prefix, token = auth_header.split(' ')
            if prefix.lower() != 'bearer':
                return None
        except ValueError:
            return None

        return self._authenticate_credentials(request, token)

    def _authenticate_credentials(self, request, token):
        try:
            # We use the SECRET_KEY from settings
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed('Invalid token')

        # Since we don't have Django Users, we return (UserPayload, Token)
        # We can simulate a User object if needed, but for now we pass the payload dict as the 'user'
        # DRF expects (user, auth)
        
        class AuthenticatedAdmin:
            def __init__(self, payload):
                self.email = payload.get('email')
                self.organization_name = payload.get('organization_name')
                self.id = payload.get('sub')
                self.is_authenticated = True
            
            def __str__(self):
                return self.email

        user = AuthenticatedAdmin(payload)
        return (user, token)

def generate_jwt(admin_data):
    """
    Generates a JWT token for the admin.
    """
    payload = {
        'sub': str(admin_data['_id']),
        'email': admin_data['email'],
        'organization_name': admin_data['organization_name'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1),
        'iat': datetime.datetime.utcnow()
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
