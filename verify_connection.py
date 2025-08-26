from database import fetch_users

if __name__ == "__main__":
    try:
        users = fetch_users()
        print("Current users in database:")
        for email, user_id in users.items():
            print(f"ID: {user_id}, Email: {email}")
        print(f"Total users: {len(users)}")
    except Exception as e:
        print(f"Error: {e}")
        print("Please check your database connection settings in the .env file")