.PHONY: help init bootstrap up down logs build shell test lint clean

# Initial development values can be overridden by .env
-include .env

PROJECT_NAME ?= flask-app
APP_PORT ?= 5000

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

up: ## Start the application and worker containers
	@echo "$(GREEN)Starting project services...$(RESET)"
	@docker compose up -d

down: ## Stop the project services
	@echo "$(YELLOW)Stopping project services...$(RESET)"
	@docker compose down

logs: ## Stream logs from project services
	@docker compose logs -f

build: ## Build project containers
	@echo "$(YELLOW)Building containers...$(RESET)"
	@docker compose build

shell: ## Open a bash shell inside the running app container
	@docker compose exec app bash

test: ## Execute tests
	@echo "$(CYAN)Running tests...$(RESET)"
	@docker compose exec app pytest

lint: ## Run lints
	@echo "$(CYAN)Running lints...$(RESET)"
	@docker compose exec app ruff check .

clean: ## Clean build and cache files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache
