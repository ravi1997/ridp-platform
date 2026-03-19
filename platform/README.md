# Reusable Internal Development Platform

This platform manages a multi-project local development environment using Docker. It provisions unified, robust "shared infrastructure" globally and allows individual backend/AI projects to connect to it seamlessly without wasting resources reinventing the wheel.

## Core Philosophy
1. **Shared Infra**: Postgres, Redis, Mongo, and S3 are run exactly once. Memory footprints stay low.
2. **Re-Usable Images**: Caching layer `python-uv-base` prevents repeating library downloads across 10 different projects.
3. **Idempotent Bootstrapping**: A new project can dynamically request its own isolated namespace (a dedicated PostgreSQL DB, isolated S3 buckets) on the shared infrastructure just by typing `make init`.

## Directory Structure

```text
platform/
├── Makefile                # Global orchestration commands (infra-up, build-base)
├── shared-infra/           # The unified databases/message brokers
│   ├── docker-compose.yml
│   └── scripts/
├── base-images/            # The foundational Dockerfiles
│   ├── python-uv-base/     # High-speed python/uv framework
│   └── ai-base/            # JupyterLab, Huggingface, Data Science
├── templates/              # Application blueprints
│   ├── flask-app/          # Flask/FastAPI domain
│   ├── nodejs-app/         # Node domain
│   └── flutter-app/        # Flutter Web domain
```

## Quick Start (Initial Setup)

Before you code your first project, bring up the foundational tier:

1. **Launch the core databases:**
   ```bash
   make infra-up
   ```

2. **Validate they are healthy:**
   ```bash
   make validate
   ```

3. **Build your shared foundational images:**
   ```bash
   make build-base
   # Optional if doing ML work:
   # make build-ai-base 
   ```

Now you are ready to use the `templates/` structure for any new apps. See `templates/flask-app/README.md` for specifics on the workflow.

## Extension & Scale
This platform is intentionally "boring" but incredibly scalable. It uses standard `docker-compose.yml`, standard `boto3` logic, and `.env` files for secrets routing.

## Linux Networking Note (`host.docker.internal`)
The Nginx gateway and application templates rely on `host.docker.internal` to route traffic from the container back to the host machine.
- **Docker Desktop (Mac/Windows/Linux)**: This works out-of-the-box.
- **Native Docker on Linux**: You may need to add `host.docker.internal:host-gateway` to your `/etc/hosts` inside the container or use `extra_hosts` in your `docker-compose.yml` if your Docker version is older than 20.10.0.
- All templates provided here include the necessary routing configuration for seamless transitions.

## Observability and Log Viewing
The shared infrastructure natively integrates [Dozzle](https://dozzle.dev/) for real-time log multiplexing with zero configuration.
- Instantly view all container logs (Infra + Apps) in your browser:
    ```bash
    make logs
    ```
    ```bash
    make status
    ```

## Volume Backups (Manual)
Since this platform uses Docker volumes for data persistence, it is recommended to perform regular backups:
- **PostgreSQL**: `docker exec shared-postgres pg_dumpall -U postgres > backup.sql`
- **MongoDB**: `docker exec shared-mongo mongodump --archive > backup.archive`
- **S3 / General Volumes**: Use a sidecar container to archive `/var/lib/docker/volumes/` or specific mount points.

## Final Implementation Note
This platform is audited periodically to maintain high standards of DevSecOps.
