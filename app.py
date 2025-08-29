from flask import Flask, jsonify, request
from sync_service import sync_users
import threading
import logging
from datetime import datetime  # Add this import

logger = logging.getLogger('user_sync')

app = Flask(__name__)

# Store the latest sync results
latest_sync_result = None

@app.route('/')
def home():
    return "User Sync Service is running! Use /sync to trigger a sync and /status to check the latest results."

@app.route('/sync', methods=['POST'])
def sync():
    """Trigger a user sync and return immediate response with process ID"""
    global latest_sync_result
    
    # Generate a simple process ID
    process_id = int(datetime.now().timestamp())
    
    def run_sync():
        global latest_sync_result
        latest_sync_result = sync_users()
        logger.info(f"Sync process {process_id} completed with result: {latest_sync_result}")
    
    # Run sync in background thread
    thread = threading.Thread(target=run_sync)
    thread.start()
    
    # Return immediate response with process ID
    response = {
        "status": "processing",
        "message": "Sync started in background",
        "process_id": process_id,
        "endpoints": {
            "status": "/status",
            "results": f"/results/{process_id}"
        }
    }
    return jsonify(response), 202

@app.route('/status')
def status():
    """Get the status of the latest sync"""
    if latest_sync_result:
        return jsonify({
            "status": "completed",
            "last_sync_result": latest_sync_result,
            "timestamp": datetime.now().isoformat()
        })
    else:
        return jsonify({
            "status": "never_run",
            "message": "No sync has been performed yet",
            "timestamp": datetime.now().isoformat()
        })

@app.route('/results/<int:process_id>')
def results(process_id):
    """Get results for a specific process ID"""
    # For simplicity, we're just returning the latest result
    # In a production system, you'd store results by process_id
    if latest_sync_result:
        return jsonify({
            "process_id": process_id,
            "result": latest_sync_result,
            "timestamp": datetime.now().isoformat()
        })
    else:
        return jsonify({
            "process_id": process_id,
            "status": "not_found",
            "message": "No results found for this process ID",
            "timestamp": datetime.now().isoformat()
        }), 404

if __name__ == '__main__':
    logger.info("Starting Flask application")
    app.run(debug=True, host='0.0.0.0', port=5000)