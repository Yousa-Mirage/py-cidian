# AGENTS.md

## Project overview

`py-cidian` is the Python binding for `cidian-rs`, analogous to the sibling
`../r-cidian` R package. It parses Sogou SCEL, QQ Pinyin QCEL/QPYD, and Baidu
BDICT/BCD dictionaries into one common Python data model.

Parsing belongs in the external `cidian-rs` crate. This repository provides
the PyO3 bridge, Python-facing API, packaging, type information, and tests.
Keep behavior aligned with `../cidian-rs` and, where language conventions
permit, with `../r-cidian`.

## Layout

- `src/lib.rs` — small PyO3 bridge to `cidian-rs`; only native conversion and
  error translation belong here.
- `src/cidian/__init__.py` — public Python API and data classes.
- `src/cidian/_core.pyi` — type declarations for the native extension.
- `tests/` — pytest suite.
- `pyproject.toml` — uv, maturin, pytest, and Ruff configuration.
- `Cargo.toml` — Rust extension and `cidian-rs` dependency configuration.
- `justfile` — canonical development commands.

## Development commands

Requires Python >= 3.10, uv, Rust >= 1.85, maturin, and just.

```sh
just sync       # create/update .venv and lock dependencies
just develop    # build the extension in place for local development
just fmt        # format Python and Rust
just check      # Ruff, rustfmt check, and Clippy with warnings denied
just test       # build the extension, then run Python and Rust tests
just build      # build the sdist and wheel
just ci         # run checks, tests, and package builds
```

Use `uv run ...` for Python tools. Do not invoke a globally installed pytest,
Ruff, maturin, or Python when a corresponding uv command is available.

## Jujutsu workflow

This project uses Jujutsu (`jj`) as the primary VCS interface even when the
checkout is Git-backed. Do not create Git branches or commits unless the user
explicitly asks for Git commands.

- Inspect work with `jj status`, `jj diff`, and `jj log`.
- Start follow-up work with `jj new` when a separate change is needed.
- Describe the current change with a Conventional Commit-style summary using
  `jj describe -m 'feat: ...'` (or `fix:`, `docs:`, `test:`, `refactor:`,
  `chore:` as appropriate).
- Use bookmarks rather than Git branches when a named reference is needed:
  `jj bookmark create <name>` or `jj bookmark set <name>`.
- Before sharing, confirm the intended revision with `jj diff` and `jj log`.
- Never run destructive history operations such as `jj abandon`, `jj restore`,
  or `jj git clean` without explicit user approval.
- Do not mix `git commit`, `git rebase`, or `git checkout` into an active jj
  workflow. Read-only Git commands are acceptable when interoperability makes
  them necessary.

Do not create a change description, bookmark, commit, or remote push unless the
user asks for it.

## API and implementation conventions

- Preserve parser output order exactly. Never normalize, sort, or deduplicate
  entries in this binding.
- Keep the native boundary narrow. Python validation and ergonomic behavior
  belong in Python; binary parsing belongs in `cidian-rs`.
- Keep `cidian_formats()`, format inference, metadata fields, entry fields, and
  `write_words()` semantically consistent with `../r-cidian`.
- Public Python APIs require type hints and docstrings. Keep `_core.pyi` in sync
  with every exported PyO3 symbol.
- Avoid `unwrap()` and `expect()` in Rust. Convert `cidian-rs` failures into
  `CidianError` and Python argument errors into standard Python exceptions.
- Add or update pytest coverage for every user-visible behavior change.
- Public packaging metadata in `pyproject.toml` and Rust package metadata in
  `Cargo.toml` must use the same release version.

## Before handing off a change

Run `just ci`. If dependency or platform constraints prevent any command from
running, report the exact command and failure rather than claiming validation
passed. Review `jj diff` so unrelated user changes are not included.
