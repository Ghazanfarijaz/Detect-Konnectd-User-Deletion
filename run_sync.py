from sync_service import sync_users
from mongo_service import get_access_token

if __name__ == "__main__":    
    # result = sync_users_comparative()
    # print('Sync completed with result:', result)
    get_access_token()
    
    result = sync_users()
    print('Sync completed with result:', result)