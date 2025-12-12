import mongomock
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch
from utils.mongo_manager import MongoManager
from authentication.models import Admin
from authentication.jwt import generate_jwt

class FailureScenariosParams:
    """Namespace for test data"""
    ORG_NAME = "FailCorp"
    ADMIN_EMAIL = "admin@fail.com"
    PASSWORD = "password123"

class SystemFailureTestSuite(APITestCase):
    
    def setUp(self):
        # Patch the MongoClient to use Mongomock
        self.mongo_patcher = patch('utils.mongo_manager.MongoClient', new=mongomock.MongoClient)
        self.mock_mongo = self.mongo_patcher.start()
        
        # Reset the singleton client in MongoManager for each test
        MongoManager._client = None
        MongoManager._db = None
        
        # Helper to create a base organization
        self.create_org_url = "/api/org/create"
        self.login_url = "/api/auth/login"
        self.update_org_url = "/api/org/update"
        self.delete_org_url = "/api/org/delete"

    def tearDown(self):
        self.mongo_patcher.stop()

    def _create_org(self, name, email, password):
        return self.client.post(self.create_org_url, {
            "organization_name": name,
            "email": email,
            "password": password
        }, format='json')

    def test_create_duplicate_organization_failure(self):
        """Test creating an organization with a name that already exists."""
        # 1. Create first time - Success
        response = self._create_org(FailureScenariosParams.ORG_NAME, FailureScenariosParams.ADMIN_EMAIL, FailureScenariosParams.PASSWORD)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # 2. Create second time - Failure (Duplicate Org)
        response_dup_name = self._create_org(FailureScenariosParams.ORG_NAME, "other@email.com", "pass")
        self.assertEqual(response_dup_name.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already exists", response_dup_name.data['error'])

    def test_create_duplicate_admin_email_failure(self):
        """Test creating an organization with an admin email that already exists."""
        # 1. Create first time
        self._create_org("Org1", FailureScenariosParams.ADMIN_EMAIL, "pass")
        
        # 2. Create second time - Failure (Duplicate Email)
        response_dup_email = self._create_org("Org2", FailureScenariosParams.ADMIN_EMAIL, "pass")
        self.assertEqual(response_dup_email.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already in use", response_dup_email.data['error'])

    def test_login_invalid_credentials(self):
        """Test login with wrong email and password."""
        # Setup
        self._create_org(FailureScenariosParams.ORG_NAME, FailureScenariosParams.ADMIN_EMAIL, FailureScenariosParams.PASSWORD)
        
        # 1. Wrong Password
        response = self.client.post(self.login_url, {
            "email": FailureScenariosParams.ADMIN_EMAIL,
            "password": "wrongpassword"
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
        # 2. Wrong Email
        response = self.client.post(self.login_url, {
            "email": "ghost@fail.com",
            "password": FailureScenariosParams.PASSWORD
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_organization_unauthorized(self):
        """Test updating an organization without a token or with wrong token."""
        self._create_org(FailureScenariosParams.ORG_NAME, FailureScenariosParams.ADMIN_EMAIL, FailureScenariosParams.PASSWORD)
        
        # 1. No Token
        response = self.client.put(self.update_org_url, {
            "organization_name": FailureScenariosParams.ORG_NAME,
            "new_organization_name": "NewName"
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN) # DRF default for anon
        
    def test_update_organization_cross_tenant_failure(self):
        """Test Admin A trying to update Organization B."""
        # Org A
        self._create_org("OrgA", "adminA@test.com", "pass")
        # Org B
        self._create_org("OrgB", "adminB@test.com", "pass")
        
        # Login A
        login_resp = self.client.post(self.login_url, {"email": "adminA@test.com", "password": "pass"})
        token_a = login_resp.data['token']
        
        # Try to update Org B using Token A
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token_a)
        response = self.client.put(self.update_org_url, {
            "organization_name": "OrgB",
            "new_organization_name": "OrgB_Hacked"
        })
        
        # Service logic should forbid this
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("not authorized", str(response.data['error']))

    def test_update_to_existing_name_failure(self):
        """Test renaming an organization to a name that already exists."""
        self._create_org("OrgA", "adminA@test.com", "pass")
        self._create_org("OrgB", "adminB@test.com", "pass")
        
        login_resp = self.client.post(self.login_url, {"email": "adminA@test.com", "password": "pass"})
        token_a = login_resp.data['token']
        
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token_a)
        response = self.client.put(self.update_org_url, {
            "organization_name": "OrgA",
            "new_organization_name": "OrgB" # Exists
        })
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already exists", response.data['error'])

    def test_delete_organization_not_found(self):
        """Test deleting a non-existent organization."""
        # Login normally
        self._create_org("OrgA", "adminA@test.com", "pass")
        login_resp = self.client.post(self.login_url, {"email": "adminA@test.com", "password": "pass"})
        token_a = login_resp.data['token']
        
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token_a)
        response = self.client.delete(self.delete_org_url, {
            "organization_name": "GhostOrg"
        })
        
        # Should be Not Found or Permission Denied (Since auth user doesn't own GhostOrg)
        # Our Logic: Get Org -> If Not Found -> Error.
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_invalid_jwt_token(self):
        """Test accessing protected route with garbage token."""
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalidtoken123')
        response = self.client.put(self.update_org_url, {})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
