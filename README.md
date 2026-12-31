# CodeBench

Technical coding interview practice platform with a Next.js + Monaco workspace, FastAPI backend, PostgreSQL catalogue/execution store, and isolated Judge0 CE sandbox.

## Architecture

| Path | Role |
| :--- | :--- |
| `apps/web` | Next.js 15 + React 19 + Tailwind v4 frontend (`localhost:3000`) with Monaco editor and docked `Testcase` / `Test Result` drawer. |
| `apps/api` | FastAPI + SQLAlchemy 2 + Alembic backend (`localhost:8000`) handling catalogue, drafts, async run/submit jobs, and differential validation. |
| `content/questions` | Public problem JSON files (`statement_md`, `examples`, `starter_code`, `signature`, `limits`). |
| `content/test_suites` | Private test-suite bundles (`public_cases`, `private_cases`, Python/Java/C++ `reference_solutions`, `brute_force`, `wrong_solutions`). Never served by public APIs. |
| `infra/judge0` | Isolated Judge0 CE `1.13.1` Compose stack, hardened `judge0.conf.example`, and `init_conf.sh` secret bootstrap. |
| `scripts/check_loc.py` | Enforces `<= 250` LOC per file and `<= 9,500` total LOC under `apps/`. |

## 5-Minute Local Quickstart

### Prerequisites
- Docker & Docker Compose
- Python 3.12+ (for local venv / seeding / offline tests)
- Node.js 20+ (optional, for running frontend checks outside Docker)

### 1. Clone, Environment & Containers

```bash
git clone [https://github.com/Pranjalprateekniet/CODEBENCH.git](https://github.com/Pranjalprateekniet/CODEBENCH.git)
cd CODEBENCH
cp .env.example .env
docker compose up -d --build
```

Services started: `postgres` (`5432`), `api` (`8000`), and `web` (`3000`).

> **Linux Port 5432 note:** If you have a local PostgreSQL service running on your host machine, stop it first (`sudo systemctl stop postgresql`) so `localhost:5432` routes to the Docker Postgres container.

### 2. Backend Venv & Database Migrations

```bash
python3 -m venv apps/api/.venv
apps/api/.venv/bin/pip install -e "apps/api[dev]"

# Apply Alembic migrations
(cd apps/api && DATABASE_URL=postgresql://codebench:codebench@localhost:5432/codebench .venv/bin/alembic upgrade head)
```

### 3. Seed Questions & Test Suites

`docker-compose.yml` mounts `./apps/api` only, so run the host CLI seeders against the exposed Postgres port (`5432`):

```bash
export DATABASE_URL=postgresql://codebench:codebench@localhost:5432/codebench

# 1. Seed public questions + dev user (APP_ENV=dev)
(cd apps/api && .venv/bin/python -m app.catalogue.importer ../../content/questions)

# 2. Validate and seed public/private test cases + reference solutions
(cd apps/api && .venv/bin/python -m app.execution.seeder ../../content/test_suites)
```

Open `http://localhost:3000` to browse the problem catalogue and workspace.

---

## Question & Test-Suite Ingestion Guide

### 1. Authoring a Question (`content/questions/<slug>.json`)
Each question file must match `QuestionPayload` in `apps/api/app/catalogue/schema.py`:
- `slug`, `version`, `title`, `difficulty` (`easy` | `medium` | `hard`), `topics`, `statement_md`, `constraints_md`, `examples`
- `starter_code` (`java`, `python`, `cpp` — Python methods use `snake_case`; Java/C++ use `camelCase` matching `signature.name`)
- `signature` (`name`, `params: [{name, type}]`, `returns` — supported types: `int`, `boolean`, `String`, `int[]`, `double[]`, `int[][]`, `TreeNode`, `ListNode`)
- `limits` (`time_ms`, `memory_kb`) and `source_metadata`

### 2. Authoring a Test-Suite Bundle (`content/test_suites/<slug>.json`)
Suite files are **generated**, not hand-written: add `tools/testgen/problems/<slug>/` (a short `problem.py` plus `ref.py`/`ref.java`/`ref.cpp`, `brute.py` and at least two `wrong_*.py`), then run `apps/api/.venv/bin/python tools/testgen/build.py <slug>`. See [`tools/testgen/DESIGN.md`](tools/testgen/DESIGN.md). Do not edit generated suites by hand; `build.py --all --check` fails when a committed suite differs from a rebuild.

Each suite file must match `TestSuiteBundle` in `apps/api/app/execution/suite_schema.py`:
- `slug`, `signature`, `comparator` (`exact` | `unordered` | `float_tolerance`)
- `public_cases` (3–5 cases) and `private_cases` (10+ cases, zero duplicate inputs across or within splits)
- `reference_solutions` (at least `python`; `java` and `cpp` recommended)
- `brute_force` (optional small-input oracle + `generated_inputs`)
- `wrong_solutions` (non-empty list of buggy implementations that the suite **must** reject)

### 3. Validate Offline (No Judge0 Required)
Run the differential publish-gate validator using the local Python subprocess runner:

```bash
(cd apps/api && .venv/bin/python -m app.execution.validator ../../content/test_suites)
```

This checks hygiene (non-empty splits, no canonical duplicate inputs, JSON round-trip), 100% Python reference pass, brute-force oracle agreement, and rejection of every entry in `wrong_solutions`.

### 4. Seed Into Postgres
`seeder.py` runs `validate_bundle()` before writing and idempotently syncs `test_cases` and `reference_solutions` by `version_id`:

```bash
(cd apps/api && DATABASE_URL=postgresql://codebench:codebench@localhost:5432/codebench .venv/bin/python -m app.execution.seeder ../../content/test_suites)
```

### 5. Pre-PR / CI Checks & Workflow
Always branch off `main` (e.g., `git checkout -b feat/ingestion-pipeline`), open a PR so GitHub Actions CI runs, and **never** commit `.env` or `infra/judge0/judge0.conf`.

Every PR must pass backend lint/tests, frontend lint/typecheck/build, and the codebase LOC cap:

```bash
# Backend checks
(cd apps/api && .venv/bin/ruff check . && .venv/bin/pytest)

# Frontend checks (install host node_modules once before running locally)
npm --prefix apps/web install
npm --prefix apps/web run lint && npm --prefix apps/web run typecheck && npm --prefix apps/web run build

# Codebase LOC cap
python3 scripts/check_loc.py
```

### 6. Adding a Question
Write `content/questions/<slug>.json`, then a problem folder `tools/testgen/problems/<slug>/` (`problem.py`, `ref.py`/`ref.java`/`ref.cpp`, `brute.py`, `wrong_*.py` including `wrong_too_slow.py`). See [`tools/testgen/DESIGN.md`](tools/testgen/DESIGN.md) for the format. Then:

```bash
apps/api/.venv/bin/python tools/testgen/build.py <slug>        # generate content/test_suites/<slug>.json
apps/api/.venv/bin/python tools/testgen/coverage.py --strict   # nothing missing, skips explained
(cd apps/api && .venv/bin/python -m app.execution.validator ../../content/test_suites)
```

---

## Optional: Isolated Judge0 VM Setup

Live code execution (`Run` / `Submit`) requires Judge0 CE `>= 1.13.1` on a dedicated Ubuntu 22.04 VM with cgroup v1 enabled. See [`infra/judge0/README.md`](infra/judge0/README.md) for cgroup setup, secret rotation via `infra/judge0/init_conf.sh`, private tunneling, and running the live `containment` + 30-reference validation suite.