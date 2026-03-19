# Phase 2: Platform Extensibility & Bootstrap Upgrade

This document outlines the major capabilities added to our Reusable Docker Development Platform, specifically regarding **automated isolated resource provisioning** and **local secrets management**.

## 1. Zero-Friction Project Bootstrapping

We have introduced a dedicated, idempotent `bootstrap` service to automatically provision project-specific infrastructure without spinning up redundant containers. 

### Why this approach?
Instead of relying on fragile bash scripts calling external binaries, we use a concise Python script (`scripts/bootstrap_resources.py`). 
This guarantees:
- **Resilience**: Natively waits for `shared-postgres` and `shared-s3` endpoints.
- **Idempotency**: Safely ignores creation if the database or buckets already exist, meaning developers can rerun it safely.
- **Modularity**: Leverages `psycopg2` and `boto3` which exist within our `python-uv-base`.

### Auto-created PostgreSQL Database
When a project is created, the bootstrap script connects via superuser to the shared Postgres instance, checks for `PROJECT_DB`, and dynamically issues a `CREATE DATABASE {db_name}` command. Your application then natively connects directly to this database instead of a shared 'postgres' database schema.

### Auto-created S3 Buckets
Instead of creating distinct blob stores, the bootstrap script evaluates the `S3_BUCKETS` environment variable (a comma-separated list natively parsed) and instructs the shared S3 Garage service to provision these buckets (e.g., `my-project-uploads`, `my-project-assets`).

## 2. Dynamic Secrets & Environment Management

We have formalized the secrets strategy:
- **`.env.example` Templates**: Both `shared-infra` and `templates/flask-app` ship with documented `.env.example` files containing sane local defaults.
- **`.gitignore` Enforcements**: Real `.env` files are universally excluded from version control.
- **`scripts/init-env.sh`**: A simple bash helper which:
  - Duplicates `.env.example` to `.env`.
  - Automatically cryptographically generates a secure `FLASK_SECRET_KEY` via OpenSSL and injects it.
- **Docker Compose Mapping**: Inside `docker-compose.yml`, the `x-env-mapping` anchor dynamically populates connection URLs securely based on the `.env` values, injecting them implicitly into the `app`, `worker`, and `bootstrap` containers. This eliminates duplicate secret entries.

## 3. The New Developer Workflow

Bootstrapping a new project is now a seamless, zero-manual-effort process:

```bash
# 1. Create a new service based off the template
cp -r platform/templates/flask-app my_new_service
cd my_new_service

# 2. Initialize local environment secrets
./scripts/init-env.sh

# 3. Provision isolated infrastructure (DB, S3 Buckets) on the shared network
docker compose run --rm bootstrap

# 4. Start the application
docker compose up -d
```

### Logical Isolation Achieved
Upon doing this, your new application remains completely isolated at the software layer (its own DB catalog, its own S3 buckets), while physically sharing the exact same fast underlying containers running in `shared-infra`. Your `app.py` receives a pre-parsed `config.py` Object seamlessly mapping to your isolated resources.
