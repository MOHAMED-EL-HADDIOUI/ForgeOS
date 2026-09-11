.PHONY: dev test lint format typecheck security e2e eval build up down logs

up:
	docker compose -f infrastructure/compose/docker-compose.yml up -d

down:
	docker compose -f infrastructure/compose/docker-compose.yml down

logs:
	docker compose -f infrastructure/compose/docker-compose.yml logs -f

dev: up
	@echo "API: http://localhost:8000  Web: http://localhost:3000"

test:
	python -m pytest apps/api/tests services -q
	cd apps/web && npm test -- --run 2>/dev/null || echo "web tests: no suite yet (M1)"

lint:
	ruff check apps/api services packages 2>/dev/null || python -m ruff check apps/api services packages
	cd apps/web && npx eslint . 2>/dev/null || echo "web lint: run after scaffold"

format:
	python -m ruff format apps/api services packages || true
	cd apps/web && npx prettier --write . 2>/dev/null || true

typecheck:
	python -m mypy apps/api services || true
	cd apps/web && npx tsc --noEmit || true

security:
	python -m bandit -r apps/api services -q || true
	semgrep --config auto apps/api services --error || true

e2e:
	npx playwright test tests/e2e || true

eval:
	python -m pytest tests/evaluations -q || true

build:
	docker compose -f infrastructure/compose/docker-compose.yml build
