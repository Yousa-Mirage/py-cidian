alias fmt := format
alias lint := check

# List all available recipes.
default:
    @just --list

# Resolve and install Python development dependencies.
sync:
    uv sync

# Build the native extension in place for local development.
develop:
    uv run maturin develop --skip-install

# Format Python and Rust sources.
format:
    uv run ruff format .
    cargo fmt --all

# Run all static checks.
check:
    uv run ruff check .
    uv run ty check .
    cargo fmt --all --check
    cargo clippy --all-targets --all-features --locked -- -D warnings

# Run the Python and Rust test suites.
test: develop
    uv run pytest
    cargo test --all-features --locked

# Build source and wheel distributions.
build:
    uv build

# Run the same validation expected before submitting a change.
ci: check test build
