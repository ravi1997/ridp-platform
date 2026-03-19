.PHONY: help infra-up infra-down infra-logs \
        create scaffold migrate doctor reload validate \
        build-base build-ai-base clean-apps

# ANSI colors
CYAN  := \033[36m
GREEN := \033[32m
YELLOW:= \033[33m
RESET := \033[0m

CLI := python3 cli.py

# ─────────────────────────────────────────────
# Help
# ─────────────────────────────────────────────
help: ## Show this help message
	@echo "$(CYAN)RIDP Platform CLI$(RESET)"
	@echo "================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(RESET) %s\n", $$1, $$2}'

# ─────────────────────────────────────────────
# Shared Infrastructure
# ─────────────────────────────────────────────
infra-up: ## Start shared infrastructure (Postgres, Redis, Mongo, S3, Nginx)
	@echo "$(CYAN)Starting shared infrastructure...$(RESET)"
	@docker network create ridp_app_network 2>/dev/null || true
	@cd shared-infra && docker compose up -d
	@echo "$(GREEN)✅ Infrastructure started.$(RESET)"

infra-down: ## Stop shared infrastructure
	@echo "$(CYAN)Stopping shared infrastructure...$(RESET)"
	@cd shared-infra && docker compose down
	@echo "$(GREEN)✅ Infrastructure stopped.$(RESET)"

infra-logs: ## Stream shared infrastructure logs
	@cd shared-infra && docker compose logs -f

infra-status: ## Show shared infrastructure container status
	@cd shared-infra && docker compose ps

# ─────────────────────────────────────────────
# Application Scaffolding & Migration
# ─────────────────────────────────────────────
scaffold: ## Scaffold a new app interactively
	@$(CLI) scaffold

# Usage: make scaffold-new FRAMEWORK=flask NAME=users-api PORT=5001
scaffold-new: ## Scaffold a new app non-interactively (FRAMEWORK= NAME= PORT=)
	@$(CLI) scaffold --framework $(FRAMEWORK) --name $(NAME) --port $(PORT) --non-interactive

# Backwards-compat alias
create: scaffold ## Alias for scaffold

# Usage: make migrate SRC=./my-project NAME=my-api PORT=5002
migrate: ## Migrate an existing external project into RIDP (SRC= NAME= PORT=)
ifndef SRC
	$(error SRC is required. Usage: make migrate SRC=./my-project NAME=my-api PORT=5002)
endif
	@$(CLI) migrate $(SRC) \
	  $(if $(NAME),--name $(NAME)) \
	  $(if $(PORT),--port $(PORT)) \
	  $(if $(OVERWRITE),--overwrite) \
	  --non-interactive --skip-deploy

# ─────────────────────────────────────────────
# Platform Tooling
# ─────────────────────────────────────────────
doctor: ## Run platform diagnostic checks
	@$(CLI) doctor

validate: ## Run shared infrastructure health checks
	@cd shared-infra/scripts && ./check_stack.sh

build-base: ## Build the python-uv-base image
	@echo "$(CYAN)Building python-uv-base...$(RESET)"
	@docker build -t local/python-uv-base base-images/python-uv-base
	@echo "$(GREEN)✅ python-uv-base built.$(RESET)"

build-ai-base: ## Build the AI/ML base image
	@echo "$(CYAN)Building ai-base...$(RESET)"
	@docker build -t local/ai-base base-images/ai-base
	@echo "$(GREEN)✅ ai-base built.$(RESET)"

reload: ## Reload Nginx gateway configuration
	@echo "$(CYAN)Reloading Nginx...$(RESET)"
	@docker exec shared-nginx-gateway nginx -s reload
	@echo "$(GREEN)✅ Nginx reloaded.$(RESET)"

clean-apps: ## Remove all apps in apps/ directory (DESTRUCTIVE)
	@echo "$(YELLOW)⚠️  This will delete everything in apps/$(RESET)"
	@read -p "Are you sure? [y/N]: " confirm && [ "$$confirm" = "y" ]
	@rm -rf apps/*
	@echo "$(GREEN)✅ apps/ cleaned.$(RESET)"
