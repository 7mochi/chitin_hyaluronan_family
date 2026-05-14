#!/usr/bin/env make

.PHONY: shell lint type-check install install-dev uninstall bump run run-load-hmmsearch run-extract-sequences run-build-kegg run-split-missing run-export-fasta

shell:
	poetry shell

lint:
	poetry run pre-commit run --all-files

type-check:
	poetry run mypy .

install:
	POETRY_VIRTUALENVS_IN_PROJECT=1 poetry install --no-root

install-dev:
	POETRY_VIRTUALENVS_IN_PROJECT=1 poetry install --no-root --with dev
	poetry run pre-commit install

uninstall:
	poetry env remove python

# To bump the version number run `make bump version=<major/minor/patch>`
# (DO NOT USE IF YOU DON'T KNOW WHAT YOU'RE DOING)
# https://python-poetry.org/docs/cli/#version
bump:
	poetry version $(version)

run:
	poetry run scripts/bootstrap.sh

run-load-hmmsearch:
	@if [ -z "$(OUTPUT_FILE)" ]; then \
		OUTPUT_FILE="" APP_COMPONENT=load-hmmsearch poetry run scripts/bootstrap.sh; \
	else \
		OUTPUT_FILE=$(OUTPUT_FILE) APP_COMPONENT=load-hmmsearch poetry run scripts/bootstrap.sh; \
	fi

run-extract-sequences:
	@if [ -z "$(INPUT_FILE)" ]; then \
		echo "Usage: make run-extract-sequences INPUT_FILE=path/to/input.parquet [OUTPUT_FILE=path]"; \
		exit 1; \
	fi
	INPUT_FILE=$(INPUT_FILE) OUTPUT_FILE=$(OUTPUT_FILE) APP_COMPONENT=extract-sequences poetry run scripts/bootstrap.sh

run-build-kegg:
	@if [ -z "$(INPUT_FILE)" ]; then \
		echo "Usage: make run-build-kegg INPUT_FILE=path/to/input.parquet [OUTPUT_FILE=path]"; \
		exit 1; \
	fi
	INPUT_FILE=$(INPUT_FILE) OUTPUT_FILE=$(OUTPUT_FILE) APP_COMPONENT=build-kegg-fasta poetry run scripts/bootstrap.sh

run-split-missing:
	@if [ -z "$(INPUT_FILE)" ]; then \
		echo "Usage: make run-split-missing INPUT_FILE=path/to/input.parquet [OUTPUT_FILE=path]"; \
		exit 1; \
	fi
	INPUT_FILE=$(INPUT_FILE) OUTPUT_FILE=$(OUTPUT_FILE) APP_COMPONENT=split-missing poetry run scripts/bootstrap.sh

run-export-fasta:
	@if [ -z "$(INPUT_FILE)" ]; then \
		echo "Usage: make run-export-fasta INPUT_FILE=path/to/input.parquet [OUTPUT_FILE=path]"; \
		exit 1; \
	fi
	INPUT_FILE=$(INPUT_FILE) OUTPUT_FILE=$(OUTPUT_FILE) APP_COMPONENT=export-fasta poetry run scripts/bootstrap.sh
