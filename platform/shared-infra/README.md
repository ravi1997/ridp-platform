# Shared Infrastructure Layer

This folder governs the singular, monolithic instances of databases and caches required by all projects.

## Components
- **Postgres** (Port 5432): Relational persistence. Backed by volume `postgres_data`.
- **Mongo** (Port 27017): Document store. Backed by volume `mongo_data`.
- **Redis** (Port 6379): In-memory cache and Celery queue broker. Backed by volume `redis_data`.
- **S3 Garage** (Ports 3900, 3903, 8501): S3-compatible blob storage object layer. Backed by volumes `garage_meta` and `garage_data`.

## Networking
All services explicitly join the external `app_network` Docker bridge. End-developer projects are attached to this exact network. Hostnames are deliberately generic but scoped:
- `shared-postgres`
- `shared-mongo`
- `shared-redis`
- `shared-s3`

## Operating
Start the layer from the root folder:
```bash
make infra-up
```

## Troubleshooting
If a container fails to start, usually port conflicts (e.g. running native Postgres on your host OS) are the cause.
```bash
make infra-logs
```

### Healthchecks
All instances possess native `<healthcheck>` blocks. Dependent project boots won't fail because Postgres typically takes up to 7 seconds to accept traffic on a cold boot.

### Modifying Default Passwords
You can create a local `.env` inside `shared-infra` bridging off `.env.example` to manipulate system credentials. (Ensure down-stream generic projects are updated with matching credentials).
