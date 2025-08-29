import requests
from config import COMPANY_ID, USERS_API_URL
from mongo_service import get_access_token  # Simple function without caching
import logging

logger = logging.getLogger('user_sync')

def get_all_users_directly():
    """Fetch all users directly using the new API with dynamic token"""
    # Get access token from MongoDB
    access_token = get_access_token()  # Simple call, no caching
    if not access_token:
        logger.error("No access token available")
        return []
    
    url = f"{USERS_API_URL}?companyId={COMPANY_ID}&limit=700"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Version": "2021-07-28",
        "Content-Type": "application/json"
    }
    
    try:
        logger.info("Fetching all users directly from GHL")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        users_data = response.json()
        users = users_data.get('users', [])
        
        logger.info(f"Successfully fetched {len(users)} users directly from GHL")
        return users
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching all users: {e}")
        return []

def get_location_details(location_id):
    """Fetch location details using location ID"""
    # Get access token from MongoDB
    access_token = get_access_token()  # Simple call, no caching
    if not access_token:
        logger.error("No access token available for location API")
        return None
    
    url = f"https://services.leadconnectorhq.com/locations/{location_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Version": "2021-07-28",
        "Content-Type": "application/json"
    }
    
    try:
        logger.info(f"Fetching location details for ID: {location_id}")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        location_data = response.json()
        location = location_data.get('location', {})
        
        logger.info(f"Successfully fetched location details: {location.get('name', 'Unknown')}")
        return location
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching location details for {location_id}: {e}")
        return None