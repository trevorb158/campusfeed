# CampusFeed: project guide

## What this is
AI-assisted college news portal. Admins publish news/adverts; each post reaches only the
students it targets (department, level, gender). A two-stage AI suggests the audience and
the admin can override. Learning project, 1 month, solo student developer.
Full requirements: docs/SRS.md (read before changing requirements or the data model).

## Stack and layout
- backend/     Spring Boot 4.2 (Java 21, Maven wrapper ./mvnw), JPA, Flyway, MySQL
- frontend/    Angular (CLI 22, Node 24), standalone components
- ml-service/  FastAPI + scikit-learn (Python 3.10, use a venv)
- docker-compose.yml  MySQL 8.4 only for now; other services added in Week 4
- scripts/     init-env.sh (creates .env), run-backend.sh, check-env.sh

## Current state
- Done: GitHub repo, MySQL in Compose (healthy), Spring Boot project generated,
  application.properties with datasource settings and ddl-auto=validate
- In progress: first run of the API with ./scripts/run-backend.sh (not yet confirmed)
- Next: Flyway V1 (roles, departments, levels), meta endpoints, Angular scaffold,
  dataset labeling (target 120 rows by end of Week 1)

## Key decisions
- Audience fields are single-valued; null means any. Author and target audience are separate.
- Two-stage targeting: role default scope, then TF-IDF + LogisticRegression classifiers for
  level and gender. ML only narrows, applies at confidence >= 0.70, else falls back to default.
- Schema is owned by Flyway; Hibernate only validates.
- Level codes: VETA, L4, L5, L6, L7-1, L7-2, L8 (same strings in DB and ML labels).
- Students register with a mandatory registration number. Posts are English only.

## Environment notes
- A system MySQL already uses port 3306, so Compose publishes ours on host port 3307.
  Native Spring Boot uses localhost:3307; inside Docker it will use mysql:3306.
- Never commit .env. Git identity for this repo is a GitHub noreply address.

## Rules for AI assistants
- The developer is learning Angular, Spring Boot, FastAPI/scikit-learn and Docker. Explain every
  file and code block in plain English, give one small chunk at a time, then 1-3 checkpoint
  questions. Prefer the simplest solution that can be understood deeply.
- Never read, print or suggest committing .env or any password/token. Refer to variable names only.
- Ask before destructive commands (docker compose down -v, git reset, rm -r) or new dependencies.
- Keep this file short; update "Current state" when a milestone finishes.
