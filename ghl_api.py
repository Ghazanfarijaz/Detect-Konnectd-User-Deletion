import requests
from config import GHL_LOCATIONS_API_TOKEN
from token_service import get_location_token
import logging

logger = logging.getLogger('user_sync')

def get_locations():
    """Fetch all locations from GHL"""
    url = "https://rest.gohighlevel.com/v1/locations/"
    headers = {
        "Authorization": f"Bearer {GHL_LOCATIONS_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        logger.info("Fetching locations from GHL")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        locations = response.json().get("locations", [])
        logger.info(f"Successfully fetched {len(locations)} locations from GHL")
        return locations
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching locations: {e}")
        return []

def get_users_by_location(location_id):
    """Fetch users for a specific location using a dynamically fetched token"""
    # Get a fresh token for this location
    token = get_location_token(location_id)
    if not token:
        logger.error(f"Cannot fetch users for location {location_id}: No token available")
        return []
    
    url = f"https://services.leadconnectorhq.com/users/?locationId={location_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Version": "2021-07-28",
        "Content-Type": "application/json"
    }
    
    try:
        logger.info(f"Fetching users for location {location_id}")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        users = response.json().get("users", [])
        logger.info(f"Successfully fetched {len(users)} users for location {location_id}")
        return users
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching users for location {location_id}: {e}")
        return []