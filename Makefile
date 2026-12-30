.PHONY: setup run test check bench build source
setup:
	uv sync --locked
	uv run playwright install chromium --only-shell
run:
	uv run --locked render
test:
	uv run --locked pytest -q
check: test
	uv run ruff check src tools tests
	uv run ruff format --check src tools tests
bench:
	uv run python tools/benchmark.py
build:
	uv build
source:
	uv run python tools/source_zip.py
