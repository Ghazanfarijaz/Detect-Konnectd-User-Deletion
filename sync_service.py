import logging
from ghl_api import get_locations, get_users_by_location
from database import get_db_connection, update_user, mark_user_deleted, get_all_users
from config import ZAPIER_WEBHOOK_URL
import requests

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('user_sync.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('user_sync')

def trigger_webhook(user_data):
    """Trigger Zapier webhook for user deletion events"""
    try:
        logger.info(f"Triggering webhook for user: {user_data['email']}")
        response = requests.post(ZAPIER_WEBHOOK_URL, json=user_data)
        response.raise_for_status()
        logger.info(f"Webhook successfully triggered for user: {user_data['email']}")
        return True
    except requests.exceptions.RequestException as e:
        logger.error(f"Error triggering webhook for {user_data['email']}: {e}")
        return False

def sync_users():
    """Main function to detect user deletions"""
    logger.info("Starting user deletion detection process")
    
    try:
        # Get all current users from database
        db_users = get_all_users()
        logger.info(f"Found {len(db_users)} users in database")
        
        # Get all locations from GHL
        locations = get_locations()
        logger.info(f"Found {len(locations)} locations in GHL")
        
        # Track all users we see in this sync
        current_ghl_users = set()
        users_processed = 0
        
        # Phase 1: Collect all current users from GHL
        for location in locations:
            location_id = location['id']
            location_name = location['name']
            logger.info(f"Processing location: {location_name} ({location_id})")
            
            # Get users for this location
            users = get_users_by_location(location_id)
            
            if users is None:
                logger.error(f"Skipping location {location_name} due to error")
                continue
                
            logger.info(f"Found {len(users)} users in location {location_name}")
            
            # Process each user in this location
            for user in users:
                ghl_user_id = user.get('id')
                email = user.get('email', '').lower()
                deleted = user.get('deleted', False)
                
                if not ghl_user_id or not email:
                    continue
                
                # Add to our set of current users
                current_ghl_users.add(ghl_user_id)
                
                # Update user record (whether new or existing)
                update_user(
                    ghl_user_id=ghl_user_id,
                    email=email,
                    name=user.get('name', ''),
                    first_name=user.get('firstName', ''),
                    last_name=user.get('lastName', ''),
                    phone=user.get('phone', ''),
                    deleted=deleted,
                    location_id=location_id
                )
                
                users_processed += 1
                logger.debug(f"Processed user {email}")
        
        # Phase 2: Detect deletions by comparing with previous state
        webhooks_triggered = 0
        
        for ghl_user_id, user_data in db_users.items():
            if ghl_user_id not in current_ghl_users and not user_data['deleted']:
                # User was in our database but not found in current GHL data
                logger.warning(f"User {user_data['email']} not found in GHL - marking as deleted")
                
                # Mark as deleted in our database
                mark_user_deleted(ghl_user_id)
                
                # Trigger webhook
                trigger_webhook({
                    "ghl_user_id": ghl_user_id,
                    "email": user_data['email'],
                    "name": user_data['name'],
                    "action": "user_deleted"
                })
                webhooks_triggered += 1
        
        logger.info(f"Sync completed! Processed {users_processed} users, triggered {webhooks_triggered} webhooks for deletions")
        return {
            "status": "success",
            "users_processed": users_processed,
            "webhooks_triggered": webhooks_triggered,
            "total_locations": len(locations)
        }
        
    except Exception as e:
        logger.error(f"Error during user sync: {e}")
        return {"status": "error", "message": str(e)}