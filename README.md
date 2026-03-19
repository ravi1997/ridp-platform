## 🌟 Platform Evolution (RIDP v2)
This repository is evolving into an industry-grade Private Developer Platform with:
- **Observability Hub**: Local Prometheus, Grafana, and OpenTelemetry (OTel) stack.
- **Modular CLI**: Extensible Driver architecture for heterogeneous local runtimes.
- **Hardware Optimization**: Native GPU passthrough and RAM-disk database caching.
- **Security**: Air-gapped deployment mode and TPM-ready secret validation.
- **Edge Templates**: ARM-optimized service templates for low-power targets.

## 📂 Repository Structure
- **`/platform`**: The core management engine, shared infrastructure, and template registry.
- **`apps/`**: Scaffolded microservices managed by the RIDP CLI.
- **`.github`**: Reproducible CI/CD pipelines pinned to immutable hashes.

## 🛠 Quick Start (v2)
1. **Infrastructure**: `cd platform/shared-infra && docker compose up -d`
2. **Scaffold**: `./platform/cli.py scaffold --framework flask --name my-app --enforce-health`
3. **Monitor**: Access Grafana at `http://localhost:3000` (admin/admin).

## 🛡 Security & Performance
- **Zero-Trust**: Mandatory secrets and non-root execution.
- **Performance**: High-speed Postgres transients via RAM-disk and `fsync` optimization options.
