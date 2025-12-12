import logging
import re
from pymongo import MongoClient
from pymongo.errors import CollectionInvalid, OperationFailure
from django.conf import settings

logger = logging.getLogger(__name__)

class MongoManager:
    _client = None
    _db = None

    @classmethod
    def get_client(cls):
        if cls._client is None:
            cls._client = MongoClient(settings.MONGO_URI)
        return cls._client

    @classmethod
    def get_db(cls):
        """
        Returns the database instance. 
        Note: In Mongo, the database is lazily created.
        We use the database name from the URI or default to 'master_db'.
        """
        if cls._db is None:
            client = cls.get_client()
            # Extract db name from URI or default
            try:
                db_name = client.get_database().name
            except Exception:
                db_name = 'master_db'
            
            cls._db = client[db_name]
        return cls._db

    @classmethod
    def get_collection(cls, collection_name):
        return cls.get_db()[collection_name]

    # --- Master DB Collections (Static) ---
    
    @classmethod
    def get_organizations_collection(cls):
        return cls.get_collection('organizations')

    @classmethod
    def get_admins_collection(cls):
        return cls.get_collection('admins')

    # --- Dynamic Organization Collections ---

    @classmethod
    def create_organization_collection(cls, organization_name):
        """
        Creates a new collection for the organization.
        Naming convention: org_<organization_name>
        """
        sanitized_name = cls._sanitize_org_name(organization_name)
        collection_name = f"org_{sanitized_name}"
        
        db = cls.get_db()
        
        if collection_name in db.list_collection_names():
            logger.warning(f"Collection {collection_name} already exists.")
            return collection_name

        try:
            db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
        except CollectionInvalid:
            logger.error(f"Collection creation failed for {collection_name}")
            raise

        return collection_name

    @classmethod
    def drop_organization_collection(cls, collection_name):
        """
        Drops the specified organization collection.
        This is a DESTRUCTIVE operation.
        """
        db = cls.get_db()
        if collection_name in db.list_collection_names():
            db.drop_collection(collection_name)
            logger.info(f"Dropped collection: {collection_name}")
        else:
            logger.warning(f"Collection {collection_name} does not exist, cannot drop.")

    @classmethod
    def rename_organization_collection(cls, old_collection_name, new_organization_name):
        """
        Renames an existing organization collection.
        In MongoDB, 'rename' is atomic within the same database.
        """
        sanitized_new_name = cls._sanitize_org_name(new_organization_name)
        new_collection_name = f"org_{sanitized_new_name}"
        
        db = cls.get_db()
        
        if old_collection_name not in db.list_collection_names():
             raise ValueError(f"Old collection {old_collection_name} does not exist.")
        
        if new_collection_name in db.list_collection_names():
            raise ValueError(f"Target collection {new_collection_name} already exists.")

        try:
            # Using pymongo's rename method
            db[old_collection_name].rename(new_collection_name)
            logger.info(f"Renamed collection {old_collection_name} to {new_collection_name}")
        except OperationFailure as e:
            logger.error(f"Failed to rename collection: {e}")
            raise e
            
        return new_collection_name

    @staticmethod
    def _sanitize_org_name(name):
        """
        Sanitizes organization name to be safe for collection names.
        Replaces non-alphanumeric characters with underscores.
        """
        return re.sub(r'[^a-zA-Z0-9]', '_', name).lower()
