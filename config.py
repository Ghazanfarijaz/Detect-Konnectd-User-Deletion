import os
from dotenv import load_dotenv

load_dotenv()

# PostgreSQL configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'database': os.getenv('DB_NAME'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'port': os.getenv('DB_PORT', 5432)
}

# MongoDB configuration
MONGO_URI = os.getenv('MONGO_URI')
MONGO_DB = os.getenv('MONGO_DB')
MONGO_COLLECTION = os.getenv('MONGO_COLLECTION')

# Other configuration
COMPANY_ID = os.getenv('COMPANY_ID')
USERS_API_URL = os.getenv('USERS_API_URL')
ZAPIER_WEBHOOK_URL = os.getenv('ZAPIER_WEBHOOK_URL')