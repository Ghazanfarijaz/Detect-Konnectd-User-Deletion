import requests
from config import TOKEN_ENDPOINT
import logging
import time

logger = logging.getLogger('user_sync')

# Simple in-memory token cache with expiration
token_cache = {}

def get_location_token(location_id):
    """Fetch a fresh token for a specific location"""
    # Check if we have a valid token in cache (valid for 1 hour)
    cached_token = token_cache.get(location_id)
    if cached_token and cached_token.get('expires_at', 0) > time.time():
        logger.debug(f"Using cached token for location {location_id}")
        return cached_token['token']
    
    try:
        logger.info(f"Fetching fresh token for location {location_id}")
        url = f"{TOKEN_ENDPOINT}/{location_id}"
        response = requests.get(url)
        response.raise_for_status()
        
        token_data = response.json()
        if token_data.get('success') and token_data.get('token'):
            # Cache the token with 1-hour expiration (tokens typically last longer, but we'll refresh hourly)
            token_cache[location_id] = {
                'token': token_data['token'],
                'expires_at': time.time() + 3600  # 1 hour from now
            }
            logger.info(f"Successfully fetched token for location {location_id}")
            return token_data['token']
        else:
            logger.error(f"Failed to fetch token for location {location_id}: {token_data}")
            return None
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching token for location {location_id}: {e}")
        return None