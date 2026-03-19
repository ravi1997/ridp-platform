import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError, EndpointConnectionError
from tenacity import retry, wait_fixed, stop_after_attempt, retry_if_exception_type

@retry(
    wait=wait_fixed(2),
    stop=stop_after_attempt(30),
    retry=retry_if_exception_type((psycopg2.OperationalError, Exception)),
    reraise=True
)
def wait_for_postgres(host, port, user, password):
    print(f"⏳ Waiting for PostgreSQL at {host}:{port}...")
    with psycopg2.connect(dbname="postgres", user=user, password=password, host=host, port=port) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version()")
            ver = cur.fetchone()[0]
            print(f"✅ Connected to: {ver}")
    print("✅ PostgreSQL is reachable!")

def create_database_and_role_if_not_exists(host, port, admin_user, admin_pass, dbname, app_user, app_pass):
    print(f"🔍 Checking if database '{dbname}' and role '{app_user}' exist...")
    
    with psycopg2.connect(dbname="postgres", user=admin_user, password=admin_pass, host=host, port=port) as conn:
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        with conn.cursor() as cur:
            # Check Role
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (app_user,))
            if not cur.fetchone():
                print(f"✨ Creating role '{app_user}'...")
                cur.execute(f"CREATE ROLE {app_user} WITH LOGIN PASSWORD %s", (app_pass,))
                print(f"✅ Role '{app_user}' created successfully.")
            else:
                print(f"✅ Role '{app_user}' already exists.")

            # Check Database
            cur.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s", (dbname,))
            if not cur.fetchone():
                print(f"✨ Creating database '{dbname}'...")
                cur.execute(f"CREATE DATABASE {dbname} OWNER {app_user}")
                print(f"✅ Database '{dbname}' created successfully.")
                
                # Grant privileges (needed to connect and create schemas)
                cur.execute(f"GRANT ALL PRIVILEGES ON DATABASE {dbname} TO {app_user}")
            else:
                print(f"✅ Database '{dbname}' already exists.")

@retry(
    wait=wait_fixed(2),
    stop=stop_after_attempt(int(os.getenv("S3_BOOTSTRAP_MAX_RETRIES", "30"))),
    retry=retry_if_exception_type((ClientError, EndpointConnectionError, Exception)),
    reraise=True
)
def wait_for_s3(endpoint, access_key, secret_key):
    print(f"⏳ Waiting for S3 Garage at {endpoint}...")
    s3 = boto3.client(
        's3',
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        config=Config(signature_version='s3v4', s3={'addressing_style': 'path'})
    )
    s3.list_buckets()
    print("✅ S3 Garage is reachable!")
    return s3

def create_buckets_if_not_exists(s3_client, buckets_str):
    if not buckets_str:
        print("ℹ️ No S3 buckets specified in S3_BUCKETS.")
        return

    buckets = [b.strip() for b in buckets_str.split(',') if b.strip()]
    
    for bucket in buckets:
        print(f"🔍 Checking if S3 bucket '{bucket}' exists...")
        try:
            s3_client.head_bucket(Bucket=bucket)
            print(f"✅ Bucket '{bucket}' already exists.")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                print(f"✨ Creating bucket '{bucket}'...")
                s3_client.create_bucket(Bucket=bucket)
                print(f"✅ Bucket '{bucket}' created successfully.")
            else:
                print(f"❌ Error checking bucket '{bucket}': {e}")

if __name__ == "__main__":
    print("-" * 50)
    print("🚀 Starting Project Bootstrap Process")
    print("-" * 50)

    # 1. Database Setup
    target_db = os.getenv("PROJECT_DB")
    pg_host = os.getenv("PG_HOST", "shared-postgres")
    pg_port = os.getenv("PG_PORT", "5432")
    pg_user = os.getenv("SHARED_POSTGRES_USER", "postgres")
    pg_pass = os.getenv("SHARED_POSTGRES_PASSWORD", "postgres")
    
    project_name = os.getenv("PROJECT_NAME", "my_project")
    app_db_user = os.getenv("APP_DB_USER", f"{project_name}_user")
    app_db_pass = os.getenv("APP_DB_PASSWORD", f"{project_name}_pass")

    if target_db:
        try:
            wait_for_postgres(pg_host, pg_port, pg_user, pg_pass)
            create_database_and_role_if_not_exists(pg_host, pg_port, pg_user, pg_pass, target_db, app_db_user, app_db_pass)
        except Exception as e:
            print(f"❌ PostgreSQL Bootstrap Failed: {e}")
            sys.exit(1)
    else:
        print("ℹ️ PROJECT_DB not set. Skipping PostgreSQL setup.")

    # 2. S3 Setup
    s3_endpoint = os.getenv("S3_ENDPOINT_URL", "http://shared-s3:3900")
    s3_access = os.getenv("SHARED_S3_ACCESS_KEY", "admin")
    s3_secret = os.getenv("SHARED_S3_SECRET_KEY", "admin")
    s3_buckets = os.getenv("S3_BUCKETS")

    if s3_buckets:
        try:
            s3_client = wait_for_s3(s3_endpoint, s3_access, s3_secret)
            create_buckets_if_not_exists(s3_client, s3_buckets)
        except Exception as e:
            print(f"❌ S3 Bootstrap Failed: {e}")
            sys.exit(1)
    else:
        print("ℹ️ S3_BUCKETS not set. Skipping S3 bucket creation.")

    print("-" * 50)
    print("🎉 Bootstrap complete! Your project infrastructure is ready.")
    print("-" * 50)

