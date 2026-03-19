PLATFORM_DIR := platform
CLI         := python3 platform/cli.py

# ANSI colors
CYAN  := \033[36m
GREEN := \033[32m
YELLOW:= \033[33m
RESET := \033[0m

.PHONY: help up down status reload logs \
        init scaffold migrate doctor \
        build-base build-ai-base \
        validate clean-apps infra-logs

# ─────────────────────────────────────────────
# Help
# ─────────────────────────────────────────────
help: ## Show this help
	@echo "$(CYAN)RIDP Docker Development Platform$(RESET)"
	@echo "================================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-22s$(RESET) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(YELLOW)Scaffold examples:$(RESET)"
	@echo "  make scaffold FRAMEWORK=flask NAME=users-api PORT=5001"
	@echo "  make scaffold FRAMEWORK=node  NAME=web-app  PORT=3001"
	@echo "$(YELLOW)Migrate examples:$(RESET)"
	@echo "  make migrate SRC=./my-project NAME=my-api PORT=5002"

# ─────────────────────────────────────────────
# Shared Infrastructure
# ─────────────────────────────────────────────
up: ## Start shared infrastructure (Postgres, Redis, Mongo, S3, Nginx)
	@echo "$(CYAN)Starting shared infrastructure...$(RESET)"
	@docker network create ridp_app_network 2>/dev/null || true
	@cd $(PLATFORM_DIR)/shared-infra && docker compose up -d
	@echo "$(GREEN)✅ Infrastructure is up.$(RESET)"

down: ## Stop shared infrastructure
	@echo "$(CYAN)Stopping shared infrastructure...$(RESET)"
	@cd $(PLATFORM_DIR)/shared-infra && docker compose down
	@echo "$(GREEN)✅ Infrastructure stopped.$(RESET)"

infra-logs: ## Stream shared infrastructure logs
	@cd $(PLATFORM_DIR)/shared-infra && docker compose logs -f

reload: ## Reload Nginx gateway configuration
	@echo "$(CYAN)Reloading Nginx...$(RESET)"
	@docker exec shared-nginx-gateway nginx -s reload
	@echo "$(GREEN)✅ Nginx reloaded.$(RESET)"

status: ## Show platform and application status
	@echo "$(CYAN)=== Shared Infrastructure ===$(RESET)"
	@cd $(PLATFORM_DIR)/shared-infra && docker compose ps
	@echo ""
	@echo "$(CYAN)=== Active Applications ===$(RESET)"
	@docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" \
	  | grep -v "shared-" || echo "  None currently running."

logs: ## Open Dozzle log viewer (http://localhost:8080)
	@echo "$(CYAN)Checking Dozzle...$(RESET)"
	@curl -s http://localhost:8080 > /dev/null 2>&1 \
	  || (echo "Starting Dozzle..." && cd $(PLATFORM_DIR)/shared-infra && docker compose up -d dozzle)
	@echo "$(GREEN)✅ Visit http://localhost:8080 to view all container logs.$(RESET)"

# ─────────────────────────────────────────────
# Application Lifecycle
# ─────────────────────────────────────────────
# Usage: make scaffold FRAMEWORK=flask NAME=my-api PORT=5001
scaffold: ## Scaffold a new app from a platform template
ifndef NAME
	$(error NAME is required. Usage: make scaffold FRAMEWORK=flask NAME=my-api PORT=5001)
endif
	@$(CLI) scaffold \
	  $(if $(FRAMEWORK),--framework $(FRAMEWORK)) \
	  --name $(NAME) \
	  $(if $(PORT),--port $(PORT)) \
	  $(if $(NON_INTERACTIVE),--non-interactive)

# Usage: make migrate SRC=./existing-project NAME=my-api PORT=5002
migrate: ## Migrate an existing external project into RIDP
ifndef SRC
	$(error SRC is required. Usage: make migrate SRC=./my-project NAME=my-api PORT=5002)
endif
	@$(CLI) migrate $(SRC) \
	  $(if $(NAME),--name $(NAME)) \
	  $(if $(PORT),--port $(PORT)) \
	  $(if $(OVERWRITE),--overwrite) \
	  $(if $(NON_INTERACTIVE),--non-interactive --skip-deploy)

# Backwards-compat alias (was 'make init')
init: scaffold ## Alias for scaffold (backwards compat)

# ─────────────────────────────────────────────
# Platform Tooling
# ─────────────────────────────────────────────
doctor: ## Run platform diagnostic checks
	@$(CLI) doctor

validate: ## Run shared infrastructure health checks
	@cd $(PLATFORM_DIR) && $(MAKE) validate

build-base: ## Build local/python-uv-base image
	@cd $(PLATFORM_DIR) && $(MAKE) build-base

build-ai-base: ## Build local/ai-base image
	@cd $(PLATFORM_DIR) && $(MAKE) build-ai-base

clean-apps: ## Remove all scaffolded / migrated apps (DESTRUCTIVE)
	@echo "$(YELLOW)⚠️  This will delete everything in platform/apps/$(RESET)"
	@read -p "Are you sure? [y/N]: " confirm && [ "$$confirm" = "y" ]
	@rm -rf $(PLATFORM_DIR)/apps/*
	@echo "$(GREEN)✅ apps/ cleaned.$(RESET)"
