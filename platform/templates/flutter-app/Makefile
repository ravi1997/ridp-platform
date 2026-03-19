.PHONY: help init bootstrap up down logs build shell test lint clean

# Initial development values can be overridden by .env
-include .env

PROJECT_NAME ?= flutter-app
APP_PORT ?= 4000

# ANSI color codes
CYAN := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RESET := \033[0m

help: ## Show this help message
	@echo "$(CYAN)Flutter Project Commands$(RESET)"
	@echo "==========================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(RESET) %s\n", $$1, $$2}'

init: ## Initialize the project environment (.env)
	@echo "$(CYAN)Initializing environment...$(RESET)"
	@if [ ! -f .env ]; then echo "APP_PORT=$(APP_PORT)" > .env; fi

bootstrap: ## Bootstrap frontend resources (STUB)
	@echo "$(YELLOW)Flutter bootstrap is handled by Docker build. Skipping stateful provisioning.$(RESET)"

up: ## Start the Flutter web app (containerized)
	@echo "$(GREEN)Starting Flutter app...$(RESET)"
	@docker compose up -d
	@echo "App available at http://localhost:$(APP_PORT)"

down: ## Stop the app
	@echo "$(YELLOW)Stopping Flutter app...$(RESET)"
	@docker compose down

logs: ## View application logs
	@docker compose logs -f app

build: ## Build the Flutter web release image
	@echo "$(YELLOW)Building Flutter container...$(RESET)"
	@docker compose build

shell: ## Open a shell in the running container
	@docker compose exec app sh

test: ## Run Flutter tests (stub)
	@echo "$(CYAN)To run tests: flutter test$(RESET)"

lint: ## Run Flutter lints (stub)
	@echo "$(CYAN)To run lint: flutter analyze$(RESET)"

clean: ## Clean Flutter build artifacts (stub)
	@echo "$(CYAN)To run clean: flutter clean$(RESET)"
