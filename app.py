from flask import Flask, jsonify, request
from sync_service import sync_users
import threading
import logging

logger = logging.getLogger('user_sync')

app = Flask(__name__)

@app.route('/')
def home():
    return "User Sync Service is running!"

@app.route('/sync', methods=['POST'])
def sync():
    # Run sync in background thread to avoid blocking
    def run_sync():
        result = sync_users()
        logger.info(f"Sync completed with result: {result}")
    
    thread = threading.Thread(target=run_sync)
    thread.start()
    return jsonify({"message": "Sync started in background", "status": "processing"}), 202

@app.route('/status')
def status():
    return jsonify({"status": "active", "service": "user_sync"})

if __name__ == '__main__':
    logger.info("Starting Flask application")
    app.run(debug=True, host='0.0.0.0', port=5000)