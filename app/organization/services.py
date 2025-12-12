from .models import Organization
from authentication.models import Admin
from utils.mongo_manager import MongoManager
import logging

logger = logging.getLogger(__name__)

class OrganizationService:
    
    @staticmethod
    def create_organization(org_name, admin_email, admin_password):
        # 1. Validate Not Exists (Org)
        if Organization.exists(org_name):
            raise ValueError(f"Organization '{org_name}' already exists.")

        # 2. Validate Not Exists (Admin Email) - Enforce unique admin email generally (optional but good practice)
        if Admin.get_by_email(admin_email):
             raise ValueError(f"Admin email '{admin_email}' already in use.")

        try:
            # 3. Create Admin
            admin = Admin.create(admin_email, admin_password, org_name)
            
            # 4. Create Dynamic Collection
            collection_name = MongoManager.create_organization_collection(org_name)
            
            # 5. Create Organization Metadata
            org = Organization(
                organization_name=org_name,
                collection_name=collection_name,
                admin_email=admin_email
            )
            org.save()
            
            return org
            
        except Exception as e:
            logger.error(f"Error creating organization {org_name}: {e}")
            # Rollback logic could go here (delete admin if created, drop collection if created)
            # For simplicity in this scope, we assume strict failure.
            raise e

    @staticmethod
    def get_organization(org_name):
        return Organization.get_by_name(org_name)

    @staticmethod
    def update_organization(old_name, new_name, admin_user):
        """
        Updates organization name and migrates collection.
        admin_user: The authenticated admin performing the action.
        """
        org = Organization.get_by_name(old_name)
        if not org:
            raise ValueError("Organization not found.")
        
        # Authorization check
        if org.organization_name != admin_user.organization_name:
             raise PermissionError("You are not authorized to update this organization.")
             
        if Organization.exists(new_name):
             raise ValueError(f"Organization '{new_name}' already exists.")

        # Rename Collection
        old_collection = org.collection_name
        new_collection = MongoManager.rename_organization_collection(old_collection, new_name)
        
        # Update Metadata
        org.organization_name = new_name
        org.collection_name = new_collection
        org.save()
        
        # Update Admin Reference (Admin still belongs to this org)
        # We need to update the admin's organization_name field in master_db.admins
        # This wasn't explicitly asked but is required for consistency.
        admin_collection = MongoManager.get_admins_collection()
        admin_collection.update_many(
            {'organization_name': old_name},
            {'$set': {'organization_name': new_name}}
        )
        
        return org

    @staticmethod
    def delete_organization(org_name, admin_user):
        org = Organization.get_by_name(org_name)
        if not org:
             raise ValueError("Organization not found.")

        # Authorization check
        if org.organization_name != admin_user.organization_name:
             raise PermissionError("You are not authorized to delete this organization.")

        # Drop Collection
        MongoManager.drop_organization_collection(org.collection_name)
        
        # Delete Admin
        # Requirement: "Delete Admin record". Note: could be multiple admins if we supported that, but current spec implies 1 admin creation.
        # We delete by organization_name or the specific admin?
        # "Delete Admin record". Let's delete the specific admin who created it or all admins for this org.
        # Given the "One Admin Creation" in Create Org, we assume deleting all admins for this org is safest to clear master_db.
        admin_collection = MongoManager.get_admins_collection()
        admin_collection.delete_many({'organization_name': org_name})
        
        # Delete Metadata
        org.delete()
        
        return True
