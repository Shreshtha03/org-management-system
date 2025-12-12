from django.urls import path, include

urlpatterns = [
    # No admin panel logic for now as we use custom Mongo Auth
    path('api/auth/', include('authentication.urls')),
    path('api/org/', include('organization.urls')),
]
