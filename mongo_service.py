from pymongo import MongoClient
from config import MONGO_URI, MONGO_DB, MONGO_COLLECTION
import logging

logger = logging.getLogger('user_sync')

def get_mongo_client():
    """Create and return a MongoDB client"""
    try:
        client = MongoClient(MONGO_URI)
        return client
    except Exception as e:
        logger.error(f"Error connecting to MongoDB: {e}")
        return None

def get_access_token():
    """Retrieve access token from MongoDB with fallback to env variable"""
    try:
        # Try to get from MongoDB first
        client = get_mongo_client()
        if client:
            db = client[MONGO_DB]
            collection = db[MONGO_COLLECTION]
            
            query = {"userLocationId": ""}
            documents = list(collection.find(query))
            
            if documents:
                access_token = documents[0].get('accessToken')
                logger.info("Successfully retrieved access token from MongoDB")
                return access_token
    except Exception as e:
        logger.error(f"Error retrieving access token from MongoDB: {e}")
    
    # Fallback to environment variable if MongoDB fails
    import os
    fallback_token = os.getenv('FALLBACK_ACCESS_TOKEN')
    if fallback_token:
        logger.warning("Using fallback access token from environment variable")
        return fallback_token
    
    logger.error("No access token available from any source")
    return None