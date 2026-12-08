# CampusFeed: project guide

## What this is
AI-assisted college news portal. Staff approve the audience suggested by a small neural text
classifier; the backend strictly filters each student's feed by department, level or study
category, residence, and gender. Read docs/SRS.md and docs/PROJECT_DIRECTION.md before changing
requirements or the data model; the direction addendum supersedes conflicting v1.1 details.

## Stack and layout
- backend/     Spring Boot 4.2 (Java 21, Maven wrapper ./mvnw), JPA, Flyway, MySQL
- frontend/    Angular (CLI 22, Node 24), standalone components
- ml-service/  FastAPI + scikit-learn (Python 3.10, use a venv)
- docker-compose.yml  MySQL 8.4 only for now; other services added in Week 4
- scripts/     init-env.sh (creates .env), run-backend.sh, check-env.sh

## Current state
- Done: MySQL Compose service; Phase 1 source foundation (Flyway reference data, metadata API, and Angular presentation page).
- Before the Phase 1 demo: install frontend dependencies with `cd frontend && npm install`, start MySQL, then run the API and Angular app (see README).
- Next phases: student accounts/profile, role security, posts and exact feed filtering, neural model,
  then full student/staff screens and demo polish. Check docs/PROJECT_DIRECTION.md for checkpoints.

## Key decisions
- Audience fields are department, specific level OR study category, residence, and gender; null means any.
- A TF-IDF + MLP neural classifier suggests audience labels; staff approve or edit before publishing.
- The backend enforces audience matching on every feed request; AI never publishes a post.
- Schema is owned by Flyway; Hibernate only validates.
- Canonical levels: VETA, L4, L5, L6, L7-1, L7-2, L8. Natural-language variants map to these codes.
- Residence is student-declared in v1. Posts are English only.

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
