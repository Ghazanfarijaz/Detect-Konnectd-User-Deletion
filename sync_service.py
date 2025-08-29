import logging
from ghl_api import get_all_users_directly, get_location_details
from database import get_all_users, update_user, mark_user_deleted
from config import ZAPIER_WEBHOOK_URL
import requests
from datetime import datetime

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
    """Trigger Zapier webhook for user deletion events with enhanced data"""
    try:
        logger.info(f"Triggering webhook for user: {user_data['Email']}")
        response = requests.post(ZAPIER_WEBHOOK_URL, json=user_data)
        response.raise_for_status()
        logger.info(f"Webhook successfully triggered for user: {user_data['Email']}")
        return True
    except requests.exceptions.RequestException as e:
        logger.error(f"Error triggering webhook: {e}")
        return False

def get_subaccount_name(location_id):
    """Get subaccount name from location ID"""
    if not location_id:
        logger.warning(f"no location id found")
        return "Unknown Subaccounts, no location id found"
    
    location_details = get_location_details(location_id)
    if location_details:
        return location_details.get('name', 'Unknown Subaccount')
    return "Unknown Subaccount"

def sync_users():
    """Main function to sync users between GHL and database using direct API"""
    logger.info("Starting user sync process with direct API")
    
    try:
        # Get all current users from database
        logger.info("Fetching current users from database...")
        db_users = get_all_users()
        logger.info(f"Found {len(db_users)} users in database")
        
        # Get all users directly from GHL
        logger.info("Fetching all users from GHL API...")
        users = get_all_users_directly()
        logger.info(f"Found {len(users)} users in GHL")
        
        # Track all users we see in this sync
        current_ghl_users = set()
        users_processed = 0
        webhooks_triggered = 0
        
        logger.info("Processing users from GHL...")
        # Process each user from GHL
        for user in users:
            ghl_user_id = user.get('id')
            email = user.get('email', '').lower()
            deleted = user.get('deleted', False)
            
            if not ghl_user_id or not email:
                continue
            
            # Add to our set of current users
            current_ghl_users.add(ghl_user_id)
            
            # Get the first location ID from roles (if available)
            location_id = None
            roles = user.get('roles', {})
            if roles and 'locationIds' in roles and roles['locationIds']:
                location_id = roles['locationIds'][0]
            
            # Update user record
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
            
            # Log progress every 50 users
            if users_processed % 50 == 0:
                logger.info(f"Processed {users_processed} users so far...")
        
        logger.info("Checking for deleted users...")
        # In the detection loop:
        for ghl_user_id, user_data in db_users.items():
            if ghl_user_id not in current_ghl_users and not user_data['deleted']:
                logger.warning(f"User {user_data['email']} not found in GHL - marking as deleted")
                
                mark_user_deleted(ghl_user_id)
                
                # Get location ID from array
                location_id = None
                if user_data.get('locations') and len(user_data['locations']) > 0:
                    location_id = user_data['locations'][0]
                
                # Get subaccount name PROPERLY
                subaccount_name = "Unknown Subaccount"
                if location_id:
                    location_details = get_location_details(location_id)
                    if location_details and isinstance(location_details, dict):
                        subaccount_name = location_details.get('name', 'Unknown Subaccount')
                    else:
                        logger.warning(f"Could not get location details for ID: {location_id}")
                
                # Trigger webhook
                webhook_data = {
                    "Message": "Slack Notify",
                    "Type": "deleted_user",
                    "Sr No": webhooks_triggered + 1,
                    "Firstname": user_data.get('first_name', ''),
                    "Lastname": user_data.get('last_name', ''),
                    "Email": user_data['email'],
                    "Subaccount": [subaccount_name],  # ← Now a STRING, not dict!
                    "Phone": user_data.get('phone', ''),
                    "querystring": "",
                    "ghl_user_id": ghl_user_id,
                    "action": "user_deleted",
                    "timestamp": datetime.now().isoformat()
                }
                
                if trigger_webhook(webhook_data):
                    webhooks_triggered += 1
                    
        # Prepare summary
        summary = {
            "status": "success",
            "users_processed": users_processed,
            "webhooks_triggered": webhooks_triggered,
            "total_database_users": len(db_users),
            "total_ghl_users": len(users)
        }
        
        logger.info(f"Sync completed! Summary: {summary}")
        return summary
        
    except Exception as e:
        logger.error(f"Error during user sync: {e}")
        return {"status": "error", "message": str(e)}