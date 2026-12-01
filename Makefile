
ENVIRONMENT ?= development
APP ?= app.main:app
HOST ?= 127.0.0.1
PORT ?= 8000

.PHONY: help run dev

help: ## Show available make targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-10s %s\n", $$1, $$2}'

run: ## Run the API server locally with hot reload
	ENVIRONMENT=$(ENVIRONMENT) uv run uvicorn $(APP) --host $(HOST) --port $(PORT) --reload

dev: run ## Alias for running the local dev server
