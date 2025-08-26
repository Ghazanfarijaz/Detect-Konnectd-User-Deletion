import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'database': os.getenv('DB_NAME'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'port': os.getenv('DB_PORT', 5432)
}

GHL_LOCATIONS_API_TOKEN = os.getenv('GHL_LOCATIONS_API_TOKEN')
TOKEN_ENDPOINT = os.getenv('TOKEN_ENDPOINT')
ZAPIER_WEBHOOK_URL = os.getenv('ZAPIER_WEBHOOK_URL')