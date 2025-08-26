# test_token.py
from token_service import get_location_token

if __name__ == "__main__":
    # Test with a known location ID
    location_id = "NoBS3L0peMm7AvmJUYEd"
    token = get_location_token(location_id)
    
    if token:
        print(f"Successfully fetched token for location {location_id}")
        print(f"Token: {token[:50]}...")  # Show first 50 characters
    else:
        print(f"Failed to fetch token for location {location_id}")