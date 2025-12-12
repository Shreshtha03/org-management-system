from datetime import datetime
from utils.mongo_manager import MongoManager

class Organization:
    def __init__(self, organization_name, collection_name=None, admin_email=None, created_at=None, _id=None):
        self._id = _id
        self.organization_name = organization_name
        self.collection_name = collection_name
        self.admin_email = admin_email
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def save(self):
        """
        Saves the organization metadata to master_db.organizations.
        """
        collection = MongoManager.get_organizations_collection()
        
        data = {
            'organization_name': self.organization_name,
            'collection_name': self.collection_name,
            'admin_email': self.admin_email,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
        
        # If updating existing
        if self._id:
            collection.update_one({'_id': self._id}, {'$set': data})
        else:
            result = collection.insert_one(data)
            self._id = result.inserted_id
            
        return self

    def delete(self):
        if self._id:
             collection = MongoManager.get_organizations_collection()
             collection.delete_one({'_id': self._id})

    @staticmethod
    def get_by_name(name):
        collection = MongoManager.get_organizations_collection()
        data = collection.find_one({'organization_name': name})
        if data:
            return Organization(
                organization_name=data['organization_name'],
                collection_name=data['collection_name'],
                admin_email=data.get('admin_email'),
                created_at=data.get('created_at'),
                _id=data['_id']
            )
        return None
    
    @staticmethod
    def exists(name):
        return Organization.get_by_name(name) is not None
