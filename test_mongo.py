# test_mongo.py
from mongo_service import get_access_token

if __name__ == "__main__":
    token = get_access_token()
    if token:
        print("Successfully retrieved access token from MongoDB")
        print(f"Token: {token[:50]}...")  # Show first 50 characters
    else:
        print("Failed to retrieve access token")