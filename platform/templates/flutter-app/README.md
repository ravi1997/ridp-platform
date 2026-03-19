# Flutter Web Project Template

This project is a scaffolded Flutter Web application integrated into the Internal Development Platform.

## Workflow

### 1. Initialize
Generate the local `.env` and initialize the project:
```bash
make init
```

### 2. Run Locally
The project is containerized using a multi-stage Docker build. To start the app in development (serving static assets via Nginx):
```bash
make up
make logs
```
Visit http://localhost:{{ port }} to view the app.

### 3. Build & Deploy
To rebuild the production-ready Nginx image:
```bash
make build
```

## Project Structure
- `lib/`: Flutter source code.
- `web/`: Web-specific assets and configuration.
- `Dockerfile`: Multi-stage build (Flutter SDK -> Nginx).
- `docker-compose.yml`: Local orchestration.
- `Makefile`: Standard development commands.

## Development Commands
- `make build`: Rebuild the Docker image.
- `make up`: Start the container.
- `make down`: Stop the container.
- `make logs`: View container logs.

## Integration tips
The `.env` file contains an `API_BASE_URL` example. Use this to connect to your backend services (Flask/Node) running on the same platform.
