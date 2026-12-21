import os
from pymongo import MongoClient
from pymongo.errors import PyMongoError
_client = None
_collection = None

def get_collection():
    global _client, _collection
    uri = os.getenv("MONGODB_URI", "").strip()
    if not uri:
        return None
    if _collection is None:
        try:
            _client = MongoClient(uri, serverSelectionTimeoutMS=4000)
            _client.admin.command("ping")
            _collection = _client[os.getenv("DATABASE_NAME", "deepfake_detection")]["analyses"]
        except PyMongoError:
            _client = None
            _collection = None
            return None
    return _collection
