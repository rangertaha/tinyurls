UV ?= uv
RUN ?= $(UV) run --locked --group dev --extra docs
DOCKER ?= docker

.DEFAULT_GOAL := help
.PHONY: help venv install test cover fmt lint check audit docker build docs clean

help: ## Show this help
	@awk -F ':.*## ' '/^[a-zA-Z0-9_-]+:.*## / {printf "  %-12s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

venv: ## Create a virtual environment if needed
	@test -d .venv || $(UV) venv

install: ## Install the editable project with development and docs dependencies
	$(UV) sync --locked --group dev --extra docs

test: ## Run the tests with terminal coverage
	$(RUN) pytest

cover: ## Run the tests and write htmlcov/index.html
	$(RUN) pytest --cov-report=html

fmt: ## Fix lint issues and format the code
	$(RUN) ruff check --fix .
	$(RUN) ruff format .

lint: ## Check lint, formatting and types without editing files
	$(RUN) ruff check .
	$(RUN) ruff format --check .
	$(RUN) mypy

check: lint test docs audit docker ## Run the CI checks locally (requires Docker)

audit: ## Audit locked runtime dependencies including PostgreSQL support
	@mkdir -p build
	$(UV) export --locked --no-emit-project --extra postgres --no-dev -o build/requirements.txt --quiet
	$(RUN) pip-audit -r build/requirements.txt --require-hashes --disable-pip --strict

docker: ## Build the image and check the service health endpoint
	@set -e; \
	image=$$($(DOCKER) build -q .); \
	cid=$$($(DOCKER) run --rm -d "$$image"); \
	trap '$(DOCKER) rm -f "$$cid" >/dev/null' EXIT; \
	for attempt in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do \
		if $(DOCKER) exec "$$cid" python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8888/healthz', timeout=2)" 2>/dev/null; then exit 0; fi; \
		sleep 2; \
	done; \
	$(DOCKER) logs "$$cid"; exit 1

build: ## Build the source distribution and wheel
	$(UV) build

docs: ## Build the HTML docs and treat warnings as errors
	$(RUN) sphinx-build -W --keep-going -b html docs docs/_build/html

clean: ## Remove generated files and caches, keeping .venv
	rm -rf build dist docs/_build htmlcov .coverage coverage.json .pytest_cache .mypy_cache .ruff_cache
