.PHONY: install test lint format typecheck check docs build clean

install:
	poetry install

test:
	poetry run pytest

lint:
	poetry run ruff check .
	poetry run ruff format --check .

format:
	poetry run ruff check --fix .
	poetry run ruff format .
	poetry run isort .

typecheck:
	poetry run mypy src

check: lint typecheck test

docs:
	poetry run mkdocs serve

build:
	poetry build

clean:
	rm -rf dist/
	rm -rf build/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	rm -rf *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} +
