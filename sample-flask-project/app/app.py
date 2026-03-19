import os
from flask import Flask
app = Flask(__name__)
DB_URL = os.environ.get("DATABASE_URL")
REDIS = os.environ.get("REDIS_URL")
@app.route("/health")
def health():
    return {"status": "ok"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
