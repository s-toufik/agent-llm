venv:
	uv venv

install:
	uv sync

install_dev:
	uv sync --group dev

update_dependency:
ifdef PACKAGE
	uv lock --upgrade-package $(PACKAGE)
else
	uv lock --upgrade
endif
	uv sync

test:
	uv run pytest --disable-warnings

lint:
	uv run ruff check .

imports:
	uv run lint-imports .importlinter

fix:
	uv run ruff check --fix .

format:
	uv run ruff format .

typecheck:
	uv run ty check

check:
	$(MAKE) lint
	$(MAKE) imports
	$(MAKE) typecheck
	$(MAKE) test

render:
	uv run python -c "from bootstrap.container import GatewayContainer; print(GatewayContainer.from_environment().render_gateway_config())"

run:
	uv run python -m bootstrap.application.gateway_application

clients:
	uv run python -m bootstrap.application.clients_application

clean:
	rm -rf dist src/*.egg-info .cache

docker_build:
	docker build -f devops/docker/Dockerfile -t agent-llm:local .
