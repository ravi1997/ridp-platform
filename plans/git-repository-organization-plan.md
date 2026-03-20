# Git Repository Organization Plan
## Multi-Repo Setup Analysis Report

**Analysis Date:** 2026-03-19  
**Project Path:** `/home/ravi/workspace/docker`

---

## Executive Summary

This document provides a comprehensive analysis and plan for organizing the current monorepo structure into a clean multi-repo Git setup. The project consists of a platform infrastructure layer with multiple scaffolded applications, requiring careful separation of concerns while maintaining shared tooling and infrastructure.

---

## 1. Repository Boundaries

### 1.1 Root Repository (Platform Infrastructure)

**Purpose:** Central platform management, shared infrastructure, CLI tooling, and templates

**Contents:**
```
/
├── README.md                          # Platform overview and quick start
├── Makefile                           # Root-level orchestration commands
├── package-lock.json                    # Root package lock (minimal)
├── engineering_analysis_report.md         # Engineering documentation
├── .github/
│   └── workflows/
│       └── ci.yml                    # CI/CD pipeline configuration
├── platform/                          # Core platform engine
│   ├── README.md
│   ├── Makefile
│   ├── cli.py                         # Main CLI tool
│   ├── .orchestrator_state.json
│   ├── ARCHITECTURE_AUDIT.md
│   ├── PLATFORM_UPGRADE.md
│   ├── base-images/                    # Reusable Docker base images
│   │   ├── ai-base/
│   │   │   └── Dockerfile
│   │   └── python-uv-base/
│   │       └── Dockerfile
│   ├── drivers/                        # Platform drivers
│   │   ├── base.py
│   │   └── compose.py
│   ├── governance/                      # Platform governance tools
│   │   └── linter.py
│   ├── migration/                      # Migration tooling
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── generator.py
│   │   ├── mapper.py
│   │   ├── migrator.py
│   │   ├── scanner.py
│   │   ├── stack.py
│   │   ├── validator.py
│   │   └── templates/
│   ├── shared-infra/                  # Shared infrastructure stack
│   │   ├── README.md
│   │   ├── docker-compose.yml
│   │   ├── .gitignore
│   │   ├── garage.toml
│   │   ├── grafana/                 # Monitoring dashboards
│   │   ├── nginx/                   # Gateway configuration
│   │   ├── otel/                    # OpenTelemetry config
│   │   ├── prometheus/               # Metrics collection
│   │   └── scripts/
│   ├── templates/                      # Application templates
│   │   ├── edge-service/
│   │   ├── flask-app/
│   │   ├── flutter-app/
│   │   └── nodejs-app/
│   └── docs/
│       └── generated_summary.md
└── sample-flask-project/              # Reference/sample project
```

**Repository Name Suggestion:** `ridp-platform` or `docker-platform`

---

### 1.2 Application Repositories

#### 1.2.1 form-backend Repository

**Purpose:** Full-featured forms management backend with AI capabilities

**Contents:**
```
apps/form-backend/
├── README.md                          # Application documentation
├── Makefile                           # App orchestration
├── Dockerfile                          # Production image
├── Dockerfile.linter                   # Linter image
├── .dockerignore                      # Docker ignore rules
├── .env.example                       # Environment template
├── .env.j2                           # Jinja2 environment template
├── .flake8                            # Linting configuration
├── mypy.ini                           # Type checking config
├── pytest.ini                         # Test configuration
├── docker-compose.yml                  # Production compose
├── docker-compose.dev.yml              # Development compose
├── route.md                           # API documentation
├── app.py                             # Flask application entry
├── extensions.py                       # Flask extensions
├── config/                            # Configuration modules
│   ├── celery.py
│   ├── logging.py
│   ├── redis.py
│   ├── sentry.py
│   ├── settings.py
│   └── tracing.py
├── logger/                            # Logging utilities
│   ├── __init__.py
│   ├── sla.py
│   └── unified_logger.py
├── middleware/                        # Request middleware
│   ├── request_id.py
│   └── tenant_db.py
├── models/                            # Data models
│   ├── __init__.py
│   ├── AccessControl.py
│   ├── AI.py
│   ├── AuditLog.py
│   ├── base.py
│   ├── components.py
│   ├── Dashboard.py
│   ├── enumerations.py
│   ├── Form.py
│   ├── Response.py
│   ├── SystemSettings.py
│   ├── Template.py
│   ├── TokenBlocklist.py
│   ├── TranslationJob.py
│   ├── User.py
│   ├── Workflow.py
│   └── WorkflowInstance.py
├── routes/                            # API routes
│   ├── __init__.py
│   ├── health.py
│   └── v1/
│       ├── admin/
│       │   ├── env_config_route.py
│       │   ├── system_route.py
│       │   └── system_settings_route.py
│       ├── form/
│       │   ├── __init__.py
│       │   ├── additional.py
│       │   ├── advanced_responses.py
│       │   ├── ai.py
│       │   ├── analytics.py
│       │   ├── anomaly.py
│       │   ├── expire.py
│       │   ├── export.py
│       │   ├── files.py
│       │   ├── form.py
│       │   ├── helper.py
│       │   ├── library.py
│       │   ├── misc.py
│       │   ├── nlp_search.py
│       │   ├── permissions.py
│       │   ├── responses.py
│       │   ├── summarization.py
│       │   ├── translation.py
│       │   └── validation.py
│       ├── analytics_route.py
│       ├── auth_route.py
│       ├── dashboard_route.py
│       ├── dashboard_settings_route.py
│       ├── external_api_route.py
│       ├── sms_route.py
│       ├── user_route.py
│       ├── view_route.py
│       ├── webhooks.py
│       └── workflow_route.py
├── schemas/                           # Pydantic schemas
│   ├── __init__.py
│   ├── access_control.py
│   ├── analytics_schema.py
│   ├── auth.py
│   ├── base.py
│   ├── components.py
│   ├── form.py
│   ├── response.py
│   ├── system_settings.py
│   ├── template.py
│   ├── user.py
│   └── workflow_instance.py
├── services/                          # Business logic
│   ├── __init__.py
│   ├── access_control_service.py
│   ├── ai_provider.py
│   ├── ai_service.py
│   ├── analytics_stream_service.py
│   ├── anomaly_detection_service.py
│   ├── audit_service.py
│   ├── auth_service.py
│   ├── base.py
│   ├── dashboard_service.py
│   ├── event_bus.py
│   ├── event_replay_service.py
│   ├── exceptions.py
│   ├── external_sms_service.py
│   ├── form_service.py
│   ├── nlp_service.py
│   ├── notification_service.py
│   ├── ollama_service.py
│   ├── redis_service.py
│   ├── response_service.py
│   ├── search_service.py
│   ├── sentry_service.py
│   ├── settings_service.py
│   ├── summarization_service.py
│   ├── template_service.py
│   ├── user_service.py
│   ├── vector_provider.py
│   ├── webhook_service.py
│   └── workflow_service.py
├── tasks/                             # Celery tasks
│   ├── ai_tasks.py
│   ├── form_tasks.py
│   ├── notification_tasks.py
│   └── services.py
├── workers/                           # Background workers
│   └── event_listener.py
├── tests/                             # Test suite
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth_service.py
│   ├── test_celery_tasks.py
│   ├── test_logger.py
│   ├── test_multi_tenancy.py
│   ├── test_redis_service.py
│   ├── test_sentry.py
│   └── test_tenant_isolation.py
├── utils/                             # Utility modules
│   ├── __init__.py
│   ├── encryption.py
│   ├── error_handlers.py
│   ├── exceptions.py
│   ├── jwt_handlers.py
│   ├── pii_sanitizer.py
│   ├── redis_client.py
│   ├── response_helper.py
│   ├── schema_generator.py
│   ├── security_helpers.py
│   ├── security.py
│   └── tenant_router.py
├── docs/                              # Application docs
│   ├── logging_strategy.md
│   └── PROJECT_DOCUMENTATION.md
├── scripts/                           # Utility scripts
│   ├── add_swagger_decorators.py
│   ├── bootstrap_resources.py
│   ├── export_openapi.py
│   ├── manage.py
│   ├── migrate_v1_2_0.py
│   ├── setup.sh
│   ├── test_runner.sh
│   └── schema_migrations/
│       ├── base.py
│       └── versions/
├── logs/                              # Runtime logs (generated)
│   ├── access.log
│   ├── application.log
│   ├── audit.log
│   ├── error.log
│   └── performance.log
└── .pytest_cache/                     # Test cache (generated)
```

**Repository Name Suggestion:** `form-backend` or `forms-api`

**Key Characteristics:**
- Large, complex application with 50+ files
- Full-featured with AI, workflows, analytics
- Comprehensive test suite
- Production-ready with Docker, Celery, monitoring

---

#### 1.2.2 migrated-flask Repository

**Purpose:** Simple Flask application migrated to RIDP platform

**Contents:**
```
apps/migrated-flask/
├── MIGRATION_REPORT.md               # Migration documentation
├── Makefile                         # App orchestration
├── Dockerfile                       # Docker image
├── .dockerignore                    # Docker ignore rules
├── .env.example                    # Environment template
├── .env.j2                         # Jinja2 environment template
├── docker-compose.yml               # Compose configuration
├── requirements.txt                 # Python dependencies
├── app/
│   └── app.py                     # Flask application
└── scripts/
    └── bootstrap_resources.py       # Infrastructure bootstrap
```

**Repository Name Suggestion:** `migrated-flask` or `sample-flask-api`

**Key Characteristics:**
- Minimal application (8 files)
- Simple Flask app with basic routes
- Migrated from external project
- Uses shared infrastructure (Postgres, Redis, S3)

---

#### 1.2.3 test-edge Repository

**Purpose:** Edge service template/test application

**Contents:**
```
apps/test-edge/
├── app.py                           # Edge service
├── docker-compose.yml               # Compose configuration
├── Dockerfile.edge                 # Edge-optimized Dockerfile
├── requirements.txt                 # Python dependencies
├── infra/                          # Infrastructure configs
└── scripts/                        # Utility scripts
```

**Repository Name Suggestion:** `test-edge` or `edge-service-template`

**Key Characteristics:**
- Minimal edge service (5 files)
- ARM-optimized template
- Likely for testing edge deployment

---

### 1.3 Shared Infrastructure (Root Repo Only)

The following components should remain in the root repository as they are shared across all applications:

**Platform CLI & Tooling:**
- [`platform/cli.py`](platform/cli.py) - Main CLI for scaffolding and migration
- [`platform/migration/`](platform/migration/) - Migration tooling
- [`platform/drivers/`](platform/drivers/) - Platform drivers
- [`platform/governance/`](platform/governance/) - Linting and governance

**Base Images:**
- [`platform/base-images/`](platform/base-images/) - Reusable Docker base images
  - `ai-base/` - AI-optimized base image
  - `python-uv-base/` - Python with UV package manager

**Templates:**
- [`platform/templates/`](platform/templates/) - Application scaffolding templates
  - `flask-app/` - Full Flask template
  - `nodejs-app/` - Node.js template
  - `flutter-app/` - Flutter mobile template
  - `edge-service/` - Edge-optimized template

**Shared Infrastructure Stack:**
- [`platform/shared-infra/`](platform/shared-infra/) - Docker Compose stack
  - PostgreSQL database
  - MongoDB database
  - Redis cache
  - S3-compatible storage (Garage)
  - Nginx gateway
  - Prometheus metrics
  - Grafana dashboards
  - OpenTelemetry collector
  - Dozzle log viewer

**Root Orchestration:**
- [`Makefile`](Makefile) - Root-level make targets
- [`.github/workflows/ci.yml`](.github/workflows/ci.yml) - CI/CD pipeline
- [`README.md`](README.md) - Platform documentation

---

## 2. Files to Ignore

### 2.1 Sensitive Files (Never Commit)

**All Repositories:**
```
.env                    # Actual environment files with secrets
.env.local              # Local overrides
.env.*.local           # Local overrides
*.key                  # Private keys
*.pem                  # Certificates and keys
id_rsa                  # SSH private keys
id_rsa.pub              # SSH public keys (optional)
credentials.json        # Service account credentials
secrets/               # Secrets directory
.secrets/              # Hidden secrets directory
```

**App-Specific Sensitive Files:**

**form-backend:**
```
apps/form-backend/.env                    # Contains JWT secrets, DB passwords
apps/form-backend/.env.j2                 # Template with placeholder secrets
```

**migrated-flask:**
```
apps/migrated-flask/.env               # Contains DB credentials, secret keys
apps/migrated-flask/.env.j2            # Template with placeholder secrets
```

**Root Repository:**
```
platform/shared-infra/.env            # Contains DB passwords, RPC secrets
```

**Keep These Templates:**
```
.env.example             # Safe to commit - contains defaults
.env.sample             # Safe to commit - contains defaults
```

---

### 2.2 Generated/Cached Files

**Python Applications:**
```
__pycache__/           # Python bytecode cache
*.pyc                  # Compiled Python files
*.pyo                  # Compiled Python files (Python 2)
*.pyd                  # Compiled Python extensions
.pytest_cache/         # Pytest cache
.coverage              # Coverage data file
.coverage.*             # Coverage data files
htmlcov/               # HTML coverage reports
.tox/                  # Tox environments
.eggs/                 # Setuptools eggs
.eggs-info/            # Egg metadata
dist/                  # Distribution builds
build/                  # Build artifacts
*.egg-info/            # Package metadata
```

**Node.js Applications:**
```
node_modules/           # npm dependencies
npm-debug.log*         # npm debug logs
yarn-debug.log*        # Yarn debug logs
yarn-error.log*        # Yarn error logs
.pnpm-debug.log*       # pnpm debug logs
package-lock.json       # Lock file (optional, but often committed)
```

**Docker:**
```
.docker/               # Docker build cache
*.log                  # Application logs
logs/                  # Log directories
```

**IDE and Editor Files:**
```
.vscode/               # VS Code settings
.idea/                 # JetBrains IDE settings
*.swp                  # Vim swap files
*.swo                  # Vim swap files
*~                     # Backup files
.DS_Store              # macOS Finder files
Thumbs.db              # Windows thumbnail cache
```

**OS-Specific:**
```
.DS_Store              # macOS
._*                    # macOS resource forks
Thumbs.db              # Windows
desktop.ini            # Windows
```

**Test and Build Artifacts:**
```
.pytest_cache/         # Pytest cache
.mypy_cache/           # MyPy type checking cache
.coverage              # Coverage data
.cache/                # General cache directories
```

**App-Specific Generated Files:**

**form-backend:**
```
apps/form-backend/.coverage              # Coverage data (69,632 bytes)
apps/form-backend/.pytest_cache/          # Pytest cache
apps/form-backend/logs/                   # Runtime logs
apps/form-backend/logs/access.log
apps/form-backend/logs/application.log
apps/form-backend/logs/audit.log
apps/form-backend/logs/error.log
apps/form-backend/logs/performance.log
```

**Root Repository:**
```
env/                    # Python virtual environment
platform/.orchestrator_state.json  # Runtime state
platform/templates/nodejs-app/node_modules/  # npm dependencies
```

---

### 2.3 App-Specific Files Not in Root Repo

**These files belong to individual app repos and should NOT be in the root repository:**

```
apps/form-backend/*              # All form-backend files
apps/migrated-flask/*          # All migrated-flask files
apps/test-edge/*               # All test-edge files
```

**Root repository should only contain:**
- Platform infrastructure and tooling
- Shared infrastructure (docker-compose stack)
- Templates for scaffolding
- Root-level Makefile and documentation
- CI/CD configuration

---

## 3. Existing Git State

### 3.1 Current Git Directories

**Status:** No `.git` directories found in the project structure.

**Analysis:**
- The project is NOT currently under version control with Git
- This is a clean slate for initializing new repositories
- No nested Git repositories to worry about

### 3.2 Existing Gitignore Files

**Found:**
- [`platform/shared-infra/.gitignore`](platform/shared-infra/.gitignore) - Contains basic Python/Docker ignores

**Content:**
```gitignore
.env
.idea/
.vscode/
__pycache__/
*.pyc
```

**Analysis:**
- Only one `.gitignore` file exists in shared-infra
- Apps have `.dockerignore` files that mention `.git` and `.gitignore` should be ignored
- No root-level `.gitignore` exists
- Each app repository will need its own `.gitignore`

---

### 3.3 Potential Conflicts with Nested Git Repos

**Status:** No conflicts expected.

**Reasoning:**
- No existing `.git` directories found
- The project structure is monolithic (not using Git submodules)
- Clean separation can be achieved without conflicts

**Recommendation:**
- Initialize separate Git repositories for root and each app
- Use Git submodules if apps need to reference platform tooling
- Alternatively, use a monorepo tool like `git-subrepo` or `repo`

---

## 4. Commit History Planning

### 4.1 Root Repository Commit Groups

**Repository:** `ridp-platform` (root)

**Logical Commit Groupings:**

#### Commit Group 1: Foundation & Documentation
```
Commit 1: Add platform README and overview
Files: README.md

Commit 2: Add root Makefile with orchestration commands
Files: Makefile

Commit 3: Add engineering analysis documentation
Files: engineering_analysis_report.md

Commit 4: Add CI/CD pipeline configuration
Files: .github/workflows/ci.yml
```

#### Commit Group 2: Platform Core CLI
```
Commit 5: Add platform CLI tooling
Files: 
- platform/cli.py
- platform/README.md
- platform/Makefile
- platform/.orchestrator_state.json

Commit 6: Add platform drivers
Files:
- platform/drivers/base.py
- platform/drivers/compose.py

Commit 7: Add platform governance and linting
Files:
- platform/governance/linter.py
- platform/ARCHITECTURE_AUDIT.md
- platform/PLATFORM_UPGRADE.md
```

#### Commit Group 3: Migration System
```
Commit 8: Add migration configuration and scanner
Files:
- platform/migration/config.py
- platform/migration/scanner.py
- platform/migration/__init__.py

Commit 9: Add migration mapper and dependencies
Files:
- platform/migration/mapper.py
- platform/migration/dependencies.py

Commit 10: Add migration generator and validator
Files:
- platform/migration/generator.py
- platform/migration/validator.py

Commit 11: Add migration stack and migrator
Files:
- platform/migration/stack.py
- platform/migration/migrator.py
```

#### Commit Group 4: Base Docker Images
```
Commit 12: Add AI-optimized base image
Files:
- platform/base-images/ai-base/Dockerfile
- platform/base-images/README.md

Commit 13: Add Python UV base image
Files:
- platform/base-images/python-uv-base/Dockerfile
```

#### Commit Group 5: Application Templates
```
Commit 14: Add Flask application template
Files:
- platform/templates/flask-app/
  (all files in flask-app/)

Commit 15: Add Node.js application template
Files:
- platform/templates/nodejs-app/
  (all files in nodejs-app/)

Commit 16: Add Flutter mobile template
Files:
- platform/templates/flutter-app/
  (all files in flutter-app/)

Commit 17: Add edge service template
Files:
- platform/templates/edge-service/
  (all files in edge-service/)
```

#### Commit Group 6: Shared Infrastructure
```
Commit 18: Add shared infrastructure stack configuration
Files:
- platform/shared-infra/docker-compose.yml
- platform/shared-infra/README.md
- platform/shared-infra/garage.toml

Commit 19: Add shared infrastructure services
Files:
- platform/shared-infra/nginx/default.conf
- platform/shared-infra/otel/config.yaml
- platform/shared-infra/prometheus/prometheus.yml
- platform/shared-infra/grafana/provisioning/datasources/datasource.yaml

Commit 20: Add shared infrastructure scripts and gitignore
Files:
- platform/shared-infra/scripts/check_stack.sh
- platform/shared-infra/.gitignore
- platform/shared-infra/.env.example
```

#### Commit Group 7: Documentation & Reference
```
Commit 21: Add platform documentation
Files:
- platform/docs/generated_summary.md

Commit 22: Add sample Flask project reference
Files:
- sample-flask-project/
  (all files)

Commit 23: Add root package lock file
Files:
- package-lock.json
```

**Total Estimated Commits:** 23 commits

---

### 4.2 form-backend Repository Commit Groups

**Repository:** `form-backend`

**Logical Commit Groupings:**

#### Commit Group 1: Application Foundation
```
Commit 1: Add application entry point and Flask setup
Files:
- app.py
- extensions.py
- README.md
- requirements.txt

Commit 2: Add Docker configuration
Files:
- Dockerfile
- Dockerfile.linter
- docker-compose.yml
- docker-compose.dev.yml
- .dockerignore

Commit 3: Add Makefile and development tooling
Files:
- Makefile
- .flake8
- mypy.ini
- pytest.ini
```

#### Commit Group 2: Configuration & Settings
```
Commit 4: Add application configuration modules
Files:
- config/settings.py
- config/celery.py
- config/redis.py
- config/logging.py
- config/sentry.py
- config/tracing.py
```

#### Commit Group 3: Data Models
```
Commit 5: Add base model and utilities
Files:
- models/base.py
- models/__init__.py
- models/enumerations.py

Commit 6: Add user and authentication models
Files:
- models/User.py
- models/TokenBlocklist.py

Commit 7: Add form and response models
Files:
- models/Form.py
- models/Response.py
- models/components.py

Commit 8: Add workflow and dashboard models
Files:
- models/Workflow.py
- models/WorkflowInstance.py
- models/Dashboard.py

Commit 9: Add remaining models
Files:
- models/AccessControl.py
- models/AI.py
- models/AuditLog.py
- models/SystemSettings.py
- models/Template.py
- models/TranslationJob.py
```

#### Commit Group 4: API Routes - Core
```
Commit 10: Add route initialization and health check
Files:
- routes/__init__.py
- routes/health.py

Commit 11: Add authentication routes
Files:
- routes/v1/auth_route.py

Commit 12: Add user management routes
Files:
- routes/v1/user_route.py

Commit 13: Add dashboard routes
Files:
- routes/v1/dashboard_route.py
- routes/v1/dashboard_settings_route.py
```

#### Commit Group 5: API Routes - Forms
```
Commit 14: Add form CRUD routes
Files:
- routes/v1/form/form.py
- routes/v1/form/helper.py

Commit 15: Add form advanced features
Files:
- routes/v1/form/advanced_responses.py
- routes/v1/form/analytics.py
- routes/v1 form/anomaly.py

Commit 16: Add form AI and NLP features
Files:
- routes/v1/form/ai.py
- routes/v1/form/nlp_search.py
- routes/v1/form/summarization.py
- routes/v1/form/translation.py

Commit 17: Add form utilities and exports
Files:
- routes/v1/form/additional.py
- routes/v1 form/export.py
- routes/v1/form/files.py
- routes/v1/form/library.py
- routes/v1/form/misc.py
- routes/v1/form/permissions.py
- routes/v1/form/responses.py
- routes/v1/form/validation.py
```

#### Commit Group 6: API Routes - Additional
```
Commit 18: Add workflow and analytics routes
Files:
- routes/v1/workflow_route.py
- routes/v1/analytics_route.py

Commit 19: Add admin and system routes
Files:
- routes/v1/admin/system_route.py
- routes/v1/admin/system_settings_route.py
- routes/v1/admin/env_config_route.py

Commit 20: Add remaining routes
Files:
- routes/v1/external_api_route.py
- routes/v1/sms_route.py
- routes/v1/view_route.py
- routes/v1/webhooks.py
```

#### Commit Group 7: Business Logic Services
```
Commit 21: Add base service and utilities
Files:
- services/base.py
- services/exceptions.py

Commit 22: Add authentication and user services
Files:
- services/auth_service.py
- services/user_service.py

Commit 23: Add form and response services
Files:
- services/form_service.py
- services/response_service.py

Commit 24: Add workflow and dashboard services
Files:
- services/workflow_service.py
- services/dashboard_service.py

Commit 25: Add AI and analytics services
Files:
- services/ai_service.py
- services/ai_provider.py
- services/analytics_stream_service.py
- services/anomaly_detection_service.py
- services/nlp_service.py
- services/search_service.py
- services/summarization_service.py

Commit 26: Add remaining services
Files:
- services/access_control_service.py
- services/audit_service.py
- services/event_bus.py
- services/event_replay_service.py
- services/external_sms_service.py
- services/notification_service.py
- services/ollama_service.py
- services/redis_service.py
- services/sentry_service.py
- services/settings_service.py
- services/template_service.py
- services/vector_provider.py
- services/webhook_service.py
```

#### Commit Group 8: Background Tasks
```
Commit 27: Add Celery task definitions
Files:
- tasks/ai_tasks.py
- tasks/form_tasks.py
- tasks/notification_tasks.py
- tasks/services.py

Commit 28: Add event listener worker
Files:
- workers/event_listener.py
```

#### Commit Group 9: Utilities & Middleware
```
Commit 29: Add request middleware
Files:
- middleware/request_id.py
- middleware/tenant_db.py

Commit 30: Add utility modules
Files:
- utils/__init__.py
- utils/encryption.py
- utils/error_handlers.py
- utils/exceptions.py
- utils/jwt_handlers.py
- utils/pii_sanitizer.py
- utils/redis_client.py
- utils/response_helper.py
- utils/schema_generator.py
- utils/security_helpers.py
- utils/security.py
- utils/tenant_router.py
```

#### Commit Group 10: Schemas & Validation
```
Commit 31: Add Pydantic schemas
Files:
- schemas/__init__.py
- schemas/base.py
- schemas/auth.py
- schemas/user.py
- schemas/form.py
- schemas/response.py
- schemas/components.py
- schemas/system_settings.py
- schemas/template.py
- schemas/workflow_instance.py
- schemas/access_control.py
- schemas/analytics_schema.py
```

#### Commit Group 11: Logging & Monitoring
```
Commit 32: Add logging infrastructure
Files:
- logger/__init__.py
- logger/unified_logger.py
- logger/sla.py
- config/logging.py
```

#### Commit Group 12: Testing
```
Commit 33: Add test configuration
Files:
- tests/__init__.py
- tests/conftest.py

Commit 34: Add service tests
Files:
- tests/test_auth_service.py
- tests/test_redis_service.py
- tests/test_celery_tasks.py
- tests/test_logger.py

Commit 35: Add integration tests
Files:
- tests/test_multi_tenancy.py
- tests/test_tenant_isolation.py
- tests/test_sentry.py
```

#### Commit Group 13: Scripts & Documentation
```
Commit 36: Add utility scripts
Files:
- scripts/add_swagger_decorators.py
- scripts/bootstrap_resources.py
- scripts/export_openapi.py
- scripts/manage.py
- scripts/migrate_v1_2_0.py
- scripts/setup.sh
- scripts/test_runner.sh
- scripts/schema_migrations/base.py

Commit 37: Add application documentation
Files:
- docs/logging_strategy.md
- docs/PROJECT_DOCUMENTATION.md
- route.md
```

#### Commit Group 14: Environment Configuration
```
Commit 38: Add environment templates and gitignore
Files:
- .env.example
- .env.j2
```

**Total Estimated Commits:** 38 commits

---

### 4.3 migrated-flask Repository Commit Groups

**Repository:** `migrated-flask`

**Logical Commit Groupings:**

#### Commit Group 1: Application Setup
```
Commit 1: Add Flask application entry point
Files:
- app/app.py

Commit 2: Add Docker configuration
Files:
- Dockerfile
- docker-compose.yml
- .dockerignore
```

#### Commit Group 2: Dependencies & Tooling
```
Commit 3: Add Python dependencies
Files:
- requirements.txt

Commit 4: Add Makefile for orchestration
Files:
- Makefile
```

#### Commit Group 3: Infrastructure Integration
```
Commit 5: Add bootstrap script for shared infrastructure
Files:
- scripts/bootstrap_resources.py
```

#### Commit Group 4: Configuration & Documentation
```
Commit 6: Add environment configuration templates
Files:
- .env.example
- .env.j2

Commit 7: Add migration documentation
Files:
- MIGRATION_REPORT.md

Commit 8: Add application README
Files:
- README.md
```

**Total Estimated Commits:** 8 commits

---

### 4.4 test-edge Repository Commit Groups

**Repository:** `test-edge`

**Logical Commit Groupings:**

#### Commit Group 1: Application Setup
```
Commit 1: Add edge service application
Files:
- app.py

Commit 2: Add Docker configuration
Files:
- Dockerfile.edge
- docker-compose.yml
```

#### Commit Group 3: Dependencies
```
Commit 3: Add Python dependencies
Files:
- requirements.txt
```

#### Commit Group 4: Infrastructure
```
Commit 4: Add infrastructure configuration
Files:
- infra/
- scripts/
```

**Total Estimated Commits:** 4 commits

---

## 5. Repository Structure Summary

### 5.1 Proposed Repository Layout

```
ridp-platform/                    # Root repository
├── .github/
├── platform/
├── sample-flask-project/
├── Makefile
├── README.md
├── engineering_analysis_report.md
└── package-lock.json

form-backend/                     # Separate repository
├── app.py
├── config/
├── models/
├── routes/
├── services/
├── schemas/
├── tasks/
├── workers/
├── utils/
├── middleware/
├── logger/
├── tests/
├── docs/
├── scripts/
├── logs/ (gitignored)
├── .pytest_cache/ (gitignored)
├── .coverage (gitignored)
├── Dockerfile
├── docker-compose.yml
├── docker-compose.dev.yml
├── Makefile
├── .env.example
├── .env.j2
└── README.md

migrated-flask/                   # Separate repository
├── app/
│   └── app.py
├── scripts/
│   └── bootstrap_resources.py
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── requirements.txt
├── .env.example
├── .env.j2
├── MIGRATION_REPORT.md
└── README.md

test-edge/                        # Separate repository
├── app.py
├── infra/
├── scripts/
├── Dockerfile.edge
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 6. Gitignore Templates

### 6.1 Root Repository Gitignore

```gitignore
# Environment and secrets
.env
.env.local
.env.*.local
*.key
*.pem
secrets/
.secrets/
credentials.json

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE and editor
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store
Thumbs.db
desktop.ini

# Logs and temporary files
*.log
logs/
*.tmp
*.temp

# Docker
.docker/

# Node modules (for templates)
platform/templates/nodejs-app/node_modules/
```

---

### 6.2 Application Gitignore Template

```gitignore
# Environment and secrets
.env
.env.local
.env.*.local
*.key
*.pem
secrets/
.secrets/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
env/
venv/
ENV/
env.bak/
venv.bak/

# Testing
.pytest_cache/
.coverage
.coverage.*
htmlcov/
.tox/
.nox/
coverage.xml
*.cover
.hypothesis/
.mypy_cache/
.dmypy.json
dmypy.json

# IDE and editor
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store
Thumbs.db
desktop.ini

# Logs and temporary files
*.log
logs/
*.tmp
*.temp

# Docker
.docker/
```

---

## 7. Implementation Recommendations

### 7.1 Repository Initialization Order

**Recommended Sequence:**

1. **Initialize Root Repository First**
   - Initialize `ridp-platform` repository
   - Create root `.gitignore`
   - Make initial commits following the planned structure

2. **Initialize Application Repositories**
   - Initialize `form-backend` repository
   - Initialize `migrated-flask` repository
   - Initialize `test-edge` repository
   - Each with their own `.gitignore`

3. **Clean Up Source Directory**
   - After all repositories are initialized and pushed to remote
   - Remove `apps/` directory from root repository
   - Ensure no cross-contamination

### 7.2 Remote Repository Setup

**Suggested Repository Names:**

- **Root:** `ridp-platform` or `docker-platform`
- **Form Backend:** `form-backend` or `forms-api`
- **Migrated Flask:** `migrated-flask` or `sample-flask-api`
- **Test Edge:** `test-edge` or `edge-service-template`

**Suggested Organization Structure:**

```
organization/
├── ridp-platform/        # Root repository
├── form-backend/         # Form backend app
├── migrated-flask/       # Migrated Flask app
└── test-edge/           # Edge service template
```

### 7.3 Cross-Repository Dependencies

**Option 1: Git Submodules**
- Use Git submodules if apps need to reference platform tooling
- Allows apps to pull in platform templates or CLI

**Option 2: Independent Repositories**
- Keep repositories completely independent
- Apps reference platform via remote URLs or package installation
- Simpler but less integrated

**Option 3: Monorepo Tool**
- Use tools like `git-subrepo` or `repo`
- Maintains monorepo structure with separate Git histories
- Best of both worlds

**Recommendation:** Start with independent repositories (Option 2) for simplicity. Consider Git submodules (Option 1) if tight integration is needed.

---

## 8. Risk Assessment and Mitigation

### 8.1 Identified Risks

| Risk | Impact | Mitigation |
|-------|----------|------------|
| **Sensitive data in commits** | HIGH | Comprehensive `.gitignore` patterns, pre-commit hooks to block secrets |
| **Nested Git conflicts** | MEDIUM | Clean initialization sequence, no existing Git repos to conflict |
| **Lost commit history** | MEDIUM | Careful commit planning preserves logical history |
| **Cross-repo dependencies** | MEDIUM | Document dependencies clearly, use version tags |
| **Infrastructure drift** | LOW | Keep infrastructure in root repo, version tags for compatibility |

### 8.2 Security Considerations

**Critical:**
- Never commit `.env` files with real secrets
- Use `.env.example` templates only
- Implement pre-commit hooks to scan for secrets
- Rotate secrets after migration

**Recommended Pre-commit Hook:**
```bash
#!/bin/bash
# Prevent committing sensitive files
if git diff --cached --name-only | grep -qE '\.env$|\.key$|\.pem$'; then
    echo "ERROR: Attempting to commit sensitive file!"
    exit 1
fi
```

---

## 9. Next Steps

### 9.1 Immediate Actions

1. **Review and Approve This Plan**
   - Confirm repository boundaries
   - Validate commit groupings
   - Approve gitignore patterns

2. **Create Gitignore Files**
   - Create root `.gitignore`
   - Create app-specific `.gitignore` files
   - Test patterns with `git check-ignore`

3. **Initialize Git Repositories**
   - Follow the recommended sequence
   - Use planned commit groups
   - Tag initial releases

4. **Set Up Remote Repositories**
   - Create repositories on Git hosting platform
   - Push local repositories
   - Configure branch protection rules

### 9.2 Post-Migration Actions

1. **Update Documentation**
   - Update README files with new repository URLs
   - Document cross-repo dependencies
   - Add contribution guidelines

2. **Configure CI/CD**
   - Update `.github/workflows/ci.yml` for multi-repo setup
   - Add repository-specific workflows
   - Configure automated testing

3. **Clean Up**
   - Remove `apps/` directory from root repository
   - Archive old monorepo structure
   - Update local development workflows

---

## 10. Conclusion

This analysis provides a comprehensive plan for transforming the current monorepo structure into a clean multi-repo Git setup. The plan includes:

- **Clear repository boundaries** separating platform infrastructure from applications
- **Comprehensive gitignore patterns** to protect sensitive data
- **Logical commit groupings** that reflect professional development practices
- **Risk mitigation strategies** to ensure smooth migration
- **Implementation recommendations** for successful execution

The proposed structure maintains the platform's ability to scaffold and manage applications while providing clean separation of concerns for version control and independent development cycles.

---

**Document Version:** 1.0  
**Last Updated:** 2026-03-19
