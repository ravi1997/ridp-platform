import os
import logging
import json
from datetime import datetime
from flask import Flask, jsonify
from config import settings
from opentelemetry import trace
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

# Initialize OpenTelemetry (v2 Feature)
try:
    provider = TracerProvider()
    processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://shared-otel-collector:4317")))
    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)
except Exception as e:
    print(f"⚠️  OpenTelemetry initialization failed: {e}")

class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name
        })

logging.basicConfig(level=logging.INFO)
root_logger = logging.getLogger()
for handler in root_logger.handlers:
    root_logger.removeHandler(handler)
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(JSONFormatter())
root_logger.addHandler(stream_handler)

app = Flask(__name__)
app.config.from_mapping(settings.model_dump())

# Instrument Flask
try:
    FlaskInstrumentor().instrument_app(app)
except Exception as e:
    print(f"⚠️  Flask instrumentation failed: {e}")

@app.route("/")
def index():
    return jsonify({
        "status": "ok",
        "project_name": settings.PROJECT_NAME,
        "message": "Welcome to the Reusable Development Platform API!",
        "database_url": settings.DATABASE_URL,
        "s3_buckets": settings.get_s3_buckets
    })

from sqlalchemy import text
from sqlalchemy.engine import create_engine

# Initialize database engine once for efficiency and connection pooling
db_engine = create_engine(settings.DATABASE_URL)

@app.route("/health")
def health():
    results = {"status": "healthy", "checks": {}}
    overall_status = 200

    # 1. Database Check (SQL)
    try:
        with db_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        results["checks"]["database"] = "ok"
    except Exception as e:
        results["checks"]["database"] = f"error: {str(e)}"
        overall_status = 503

    # 2. Redis Check
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        results["checks"]["redis"] = "ok"
    except Exception as e:
        results["checks"]["redis"] = f"error: {str(e)}"
        overall_status = 503

    # 3. S3 Check (Optional check if buckets configured)
    if settings.S3_BUCKETS:
        try:
            import boto3
            from botocore.config import Config
            s3 = boto3.client(
                's3',
                endpoint_url=settings.S3_ENDPOINT_URL,
                aws_access_key_id=os.getenv("SHARED_S3_ACCESS_KEY", "admin"),
                aws_secret_access_key=os.getenv("SHARED_S3_SECRET_KEY", "admin"),
                config=Config(signature_version='s3v4', s3={'addressing_style': 'path'})
            )
            s3.list_buckets()
            results["checks"]["s3"] = "ok"
        except Exception as e:
            results["checks"]["s3"] = f"error: {str(e)}"
            overall_status = 503

    if overall_status != 200:
        results["status"] = "unhealthy"

    return jsonify(results), overall_status

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=settings.APP_PORT)
