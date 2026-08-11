# Project Rules

This document defines the generic design, structure, organization and
methodology rules applied to this project. It is the canonical companion to
`AGENTS.md` (agent instructions) and `BACKLOG.md` (task tracking); prefer them
for anything operational and point-of-truth.

> These rules are written generically so they can be reused across projects.
> Replace the bracketed placeholders with the actual project names.

---

## 1. Architecture

### 1.1 Layering and Dependency Inversion (DIP)

- The system is a multi-layer, clean/hexagonal architecture:
  `core` (pure domain) → `application` (contracts) → `services` (orchestration)
  → `infrastructure` (implementations).
- **Rule:** an outer layer may depend only on the abstractions of the layer
  below it. `application` depends on `core`; `services` depends on
  `application` interfaces and `core`.
- **Rule:** nothing above `infrastructure` may import concrete infrastructure
  libraries (ML frameworks, parsers, filesystem, network). Those must live
  exclusively in `infrastructure/`.
- All concrete implementations are injected into the orchestration layer
  through the interfaces in `application/` (Dependency Injection).

### 1.2 SOLID principles

- **SRP:** one responsibility per module. A document extractor must not know
  how to translate; a translation engine must not know how to write files.
- **OCP:** new document formats or new AI engines are added as new
  implementations of existing interfaces, without modifying existing code.
- **LSP:** any implementation of a provider or processor interface is
  interchangeable without changing the service that uses it.
- **ISP:** interfaces are small and specific; each exposes only the methods the
  caller needs.
- **DIP:** the application layer depends on abstractions, never on concrete
  engines.

### 1.3 Directory layout

```
<package>/
  core/                        # pure domain
    types.py                   # domain enums and types
    models.py                  # immutable DTOs
    exceptions.py              # base exception and domain exceptions
  application/                 # contracts only (interfaces)
  services/                    # orchestration
  infrastructure/              # implementations
    logging/                   # centralized logger configuration
    providers/                 # concrete engines (AI/ML)
    processors/                # concrete document parsers and file I/O
tests/
  unit/                        # mocked, isolated
  integration/                 # real I/O and real engines
```

---

## 2. Methodology & workflow

### 2.1 Branching

- Three long-lived branches: `main` (production), `qa` (validation), `dev`
  (integration).
- **Rule:** never commit or push direct edits to `main`, `qa`, or `dev`.
- Every change goes on a feature branch named
  `feat|fix|refactor|docs|chore/{name}` (e.g. `feat/login`, `fix/crash-on-start`).

### 2.2 Commits

- Conventional Commits format, prefixed with `(AI)`:
  `(AI) feat: ...`, `(AI) fix: ...`, `(AI) refactor: ...`, `(AI) docs: ...`,
  `(AI) chore: ...`.
- Commit messages are written in English and describe the actual change.

### 2.3 Merge flow

- Merge `feat/*` → `dev` → `qa` → `main`.
- Merge only when all tests pass and the change has been reviewed.
- Tag releases on `main` following semantic versioning (e.g. `v1.2.0`).

### 2.4 Task flow (per task)

- Read `BACKLOG.md`, take the first uncompleted task (`[ ]`).
- Create the feature branch.
- Write tests alongside the code; a task is **done only when its unit and
  integration tests pass** (TDD / Definition of Done).
- Run lint, typecheck, and the test suite after each task.
- Request approval before merging; merge to `dev`, then proceed to the next
  task.

---

## 3. Code style & conventions

- Strict typing; `snake_case` for variables and functions; classes in `PascalCase`.
- No `Any` without a written justification.
- Variables, classes, functions, files and identifiers are named in English.
- Comments only when they add value; docstrings on public modules/functions.
- Line length: 100 characters (linter configuration).
- Linter: **ruff** (or the project's configured linter).

### 3.1 Dependencies

- Use the project's package manager (e.g. `uv`); no ad-hoc `requirements.txt`.
- Heavy ML runtimes are installed with the appropriate variant for the target
  environment (e.g. CPU-only build); never reintroduce unwanted builds.
- Warn the team before updating dependencies.

---

## 4. Domain rules

- Core domain concepts are modelled as explicit enums in the domain layer,
  mapping to standard codes (e.g. ISO codes).
- Sentinels used for "automatic" behavior may be a source, never a target.

---

## 5. Logging

- Centralized configuration lives in `infrastructure/logging/`.
- The domain/core layer never configures handlers.
- Modules obtain loggers via `logging.getLogger(__name__)`.
- The global level is driven by an environment variable (e.g. `LOG_LEVEL`).
- Format: `[Timestamp][Level][Module]`.
- Levels: `DEBUG` (internal details/iterations), `INFO` (start/end of
  operations, detected values, created files), `ERROR`/`CRITICAL` (exceptions).

---

## 6. Error handling

- Create a **base exception class** in the domain exceptions module and derive
  domain-specific exceptions from it, one per major concern (e.g.
  `TranslationError`, `DocumentProcessError`).
- Infrastructure errors are caught and wrapped into domain exceptions before
  they reach the outer layers; never leak library exceptions to the
  domain/application.

---

## 7. Definition of Done

A task is done when:

- Code follows the conventions above.
- Unit and integration tests are written and pass.
- Lint and build are green.
- Coverage is ≥ 80% (configured in the coverage tool, e.g. `fail_under = 80`).
- Documentation (`README.md`, `RULES.md`, `BACKLOG.md`) is up to date.

---

## 8. Configuration & environments

- Three environments: `dev`, `qa`, `main`.
- Environment variables are stored in `.env*` files, which are never committed;
  `.env.example` documents them.
- Enable automated secret detection; never push secrets or credentials.

---

## 9. CI/CD

- GitHub Actions (or the project's CI) runs lint + unit/integration tests on
  `push`/`pull_request` to `main`.
- Heavy assets (e.g. ML model caches) are cached to avoid re-downloads.
- Optional job: run the tool over sample inputs on pushes to `main` and commit
  the generated artifacts.

---

## 10. Don'ts

- Do not commit `.env*` files, credentials, or secrets.
- Do not commit runtime data/log directories (not versioned).
- Do not install dependencies without team awareness.
- Do not commit or merge without explicit authorization.
- Do not force-push, rebase, or touch `main`/`master` directly.