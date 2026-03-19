# Project Template Workflow

This directory is a pristine copyable template for starting a brand-new backend or AI pipeline service.

## Capabilities
- Isolated App context mapped externally to shared DB instances.
- Automatic creation of Project-Specific Object-Storage buckets.
- Automatic provisioning of a Project-Specific PostgreSQL Database Catalog.
- Centralized configurations (`app/config.py`).
- Integrated Makefile for effortless command-line scaffolding.

## Workflow: Creating a New Service

### 1. Copy the Template
Duplicate a template using the `cli.py` script: 
```bash
./cli.py
cd apps/my-cool-service
```

### 2. Initialize and Bootstrap
Run the initialization step. This will generate local environment variables (`.env`) giving you a cryptographically secure Flask Secret Key, and executing the cross-connection to Auto-Generate your PostgreSQL Database mapping & S3 mappings.
```bash
make init
```

*Note: `make init` pauses so you can edit the `.env` file first (to change your DB name or project prefix). Then it invokes the bootstrap phase.*

### 3. Start Developing
Now that the infrastructure namespace is assigned exclusively to your `my-cool-service`, boot it:
```bash
make up
make logs
```

The `./app` and `./workers` modules are dynamically volume-mounted to the container. Any Python changes made natively reflect in the active debugger!

## How It Works Under The Hood
The `scripts/bootstrap_resources.py` is invoked inside a specialized lightweight docker container. It leverages `PG_HOST` and standard Python AWS interfaces (`boto3`) to poll `shared-s3` and `shared-postgres`. It runs idempotent queries (`CREATE DATABASE IF NOT EXISTS`, `head_bucket`). So running `make bootstrap` 100 times safely operates cleanly without errors.
