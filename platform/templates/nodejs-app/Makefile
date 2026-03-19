.PHONY: help init bootstrap up down logs build shell test lint clean

# Initial development values can be overridden by .env
-include .env

PROJECT_NAME ?= nodejs-app
APP_PORT ?= 3000

# ANSI color codes
CYAN := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RESET := \033[0m

help: ## Show this help message
	@echo "$(CYAN)Project Development Commands$(RESET)"
	@echo "==========================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(RESET) %s\n", $$1, $$2}'

init: ## Initialize the project environment (.env)
	@echo "$(CYAN)Initializing environment...$(RESET)"
	@if [ ! -f .env ]; then cp .env.example .env 2>/dev/null || echo "PORT=$(APP_PORT)" > .env; fi

bootstrap: ## Run the bootstrap script manually to provision DB & S3
	@echo "$(YELLOW)Provisioning databases and buckets...$(RESET)"
	@docker compose run --rm bootstrap

up: ## Start the application containers
	@echo "$(GREEN)Starting project services...$(RESET)"
	@docker compose up -d

down: ## Stop the project services
	@echo "$(YELLOW)Stopping project services...$(RESET)"
	@docker compose down

logs: ## View application logs
	@docker compose logs -f app

build: ## Build the release image
	@docker compose build

shell: ## Open a shell in the running container
	@docker compose exec app sh

test: ## Run tests
	@npm test

lint: ## Run lints
	@npm run lint

clean: ## Remove node_modules and build artifacts
	rm -rf node_modules
