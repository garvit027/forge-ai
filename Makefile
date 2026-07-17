.PHONY: help build up down logs shell test init

help: ## Show this help
	@egrep -h '\s##\s' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Build docker containers
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Tail logs for all services
	docker-compose logs -f

shell-backend: ## Open a shell in the backend container
	docker-compose exec backend bash

test: ## Run backend tests
	docker-compose exec backend pytest

init: build up ## Initialize and start the project
