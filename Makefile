.PHONY: setup
setup:
	cd api && uv sync

.PHONY: dev
dev:
	cd api && uv run fastapi dev payment --reload

.PHONY: run
run:
	cd api && uv run fastapi run payment

.PHONY: test
test:
	cd api && uv run pytest

.PHONY: migrate
migrate:
	cd api && uv run alembic upgrade head

.PHONY: migration
migration:
	cd api && uv run alembic revision --autogenerate -m "$(message)"

.PHONY: migration-down
migration-down:
	cd api && uv run alembic downgrade -1
