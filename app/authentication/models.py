from datetime import datetime
from utils.mongo_manager import MongoManager
from utils.security import hash_password, check_password

class Admin:
    def __init__(self, email, password=None, organization_name=None, created_at=None, _id=None):
        self._id = _id
        self.email = email
        self.password = password  # Raw password for creation
        self.organization_name = organization_name
        self.created_at = created_at or datetime.utcnow()

    def save(self):
        """
        Saves the admin to the master_db.admins collection.
        Hashes password if provided.
        """
        collection = MongoManager.get_admins_collection()
        
        data = {
            'email': self.email,
            'organization_name': self.organization_name,
            'created_at': self.created_at
        }
        
        if self.password:
            data['password_hash'] = hash_password(self.password)
            
        # Insert
        result = collection.insert_one(data)
        self._id = result.inserted_id
        return self

    @staticmethod
    def get_by_email(email):
        collection = MongoManager.get_admins_collection()
        data = collection.find_one({'email': email})
        if data:
            return data # Return dict directly for easier usage
        return None

    @staticmethod
    def create(email, password, organization_name):
        # check if exists
        if Admin.get_by_email(email):
             raise ValueError("Admin with this email already exists")
        
        admin = Admin(email, password, organization_name)
        return admin.save()
    
    @staticmethod
    def verify_credentials(email, password):
        """
        Returns the admin data (dict) if valid, else None.
        """
        data = Admin.get_by_email(email)
        if data and check_password(password, data['password_hash']):
            return data
        return None
