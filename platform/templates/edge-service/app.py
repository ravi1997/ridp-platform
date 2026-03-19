import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "device": "edge-optimized",
        "app": os.getenv("PROJECT_NAME", "unnamed-edge-service")
    })

if __name__ == '__main__':
    # Running on low-overhead port
    app.run(host='0.0.0.0', port=8080)
