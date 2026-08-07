# Contributing

Thanks for your interest in Zabavy Translator. Please review our
[Code of Conduct](../../CODE_OF_CONDUCT.md) first.

## Repository model

Three long-lived branches:

- `main` — production-ready code.
- `qa` — stable code under test/validation.
- `dev` — integration branch for ongoing development.

Every change is made on a dedicated branch:

```
feat/<name>      new functionality
fix/<name>       bug fixes
refactor/<name>  behaviour-preserving refactors
docs/<name>      documentation
chore/<name>     maintenance
```

Never commit or push directly to `main`, `qa`, or `dev`.

## Workflow

1. Branch off `dev`: `feat/my-feature`.
2. Implement (TDD) with unit + integration tests.
3. Lint with `ruff`, keep coverage ≥ 80%.
4. Commit in Conventional Commits, prefixed `(AI)`:
   `(AI) feat: add cache for model downloads`.
5. Open a PR; merge flow: `feat/*` → `dev` → `qa` → `main`.

## Definition of Done

A task is done only when:

- Code is implemented and follows project conventions.
- Unit and integration tests are written and **pass**.
- `ruff` is clean and coverage is **≥ 80%**.
- Documentation (`README.md`) is up to date.

## Commands

```bash
uv run ruff check .                 # lint
uv run pytest --cov -q             # unit + integration, coverage report
uv run pytest tests/unit -q        # fast unit tests (mocks)
uv run pytest tests/integration -q # real CPU inference (downloads model once)
```

## Conventions

- Strict typing, `snake_case`, no `any` without justification.
- SOLID + design patterns; TDD — a task isn't done without its tests.
- Layer dependencies point only to `application/` contracts.
- Never import `torch`/`transformers`/markdown parsers outside `infrastructure/`.