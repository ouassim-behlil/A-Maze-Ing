
install:
	pip install poetry
	poetry install

run:
	poetry run python a_maze_ing.py config.txt

build:
	poetry build

debug:
	poetry run python -m pdb main.py

clean:
	rm -rf **/__pycache__ __pycache__ .mypy_cache .pytest_cache .ruff_cache .hypothesis .coverage

lint:
	poetry run flake8 .
	poetry run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	poetry run flake8 .
	poetry run mypy . --strict


.PHONY: install run debug clean lint lint-strict