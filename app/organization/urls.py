from django.urls import path
from .views import (
    CreateOrganizationView,
    GetOrganizationView,
    UpdateOrganizationView,
    DeleteOrganizationView
)

urlpatterns = [
    path('create', CreateOrganizationView.as_view(), name='create-org'),
    path('get', GetOrganizationView.as_view(), name='get-org'),
    path('update', UpdateOrganizationView.as_view(), name='update-org'),
    path('delete', DeleteOrganizationView.as_view(), name='delete-org'),
]
