# Software Requirements Specification

**CampusFeed: AI-Assisted Targeted College News Portal**

> **Current product direction:** This version 1.1 SRS is the original baseline. The approved audience and neural-AI updates are recorded in [PROJECT_DIRECTION.md](PROJECT_DIRECTION.md), which takes precedence where it conflicts with this document. Update the full SRS after the mentor reviews the direction.

| Item | Detail |
| --- | --- |
| Document version | 1.1 (requirements confirmed with project owner) |
| Date | 29 November 2026 |
| Author | [Add your name] |
| Format | IEEE 830-style, adapted for a 1-month student project |
| Priority convention | MUST = required for v1; SHOULD = include if time allows |

## 1. Introduction

### 1.1 Purpose

This document specifies the requirements for **CampusFeed**, a web-based college news and advert portal in which each post is delivered only to the students it is intended for (by department, level and/or gender). It is the reference for design, implementation, testing and demo.

### 1.2 Scope

CampusFeed lets authorized staff ("admins") publish news and adverts. Students log in and see a personalized, read-only feed. When an admin writes a post, an **assistive** AI suggests the target audience; the admin reviews and may override before publishing. A super-admin dashboard shows how often admins override the AI.

The system consists of:

- an Angular web frontend,
- a Spring Boot REST backend (JWT authentication, role-based access),
- a MySQL database,
- a small Python/FastAPI service serving two scikit-learn text classifiers,
- Docker and Docker Compose packaging.

### 1.3 Objectives

- Deliver the right post to the right students using a clear, explainable **author vs. target audience** model.
- Demonstrate a realistic **human-in-the-loop ML** workflow: the AI suggests, a human decides, every correction is stored.
- Keep the ML simple and explainable (TF-IDF + Logistic Regression, top-feature reporting).
- Be completable by one student in 4 weeks while teaching Angular, Spring Boot, FastAPI/scikit-learn, MySQL and Docker.

### 1.4 Definitions

| Term | Meaning |
| --- | --- |
| Author | The admin account that created a post. |
| Target audience | The set of students a post is meant for, defined by up to three optional fields: department, level, gender. |
| Default scope | The audience implied by the author's role (Stage 1). |
| Narrowing | Restricting an audience further (for example ICT to ICT + Level 5). Narrowing never widens. |
| Suggested audience | Default scope narrowed by confident ML predictions. |
| Override | The admin publishes an audience different from the suggested one. |
| Wildcard | A null audience field, meaning "any value matches". |
| Unit | A non-academic office (Dean of Students, Finance, Principal, Student Association). |

### 1.5 References

Official documentation for Spring Boot, Spring Security, Spring Data JPA, Flyway, Angular, FastAPI and scikit-learn.

## 2. Overall Description

### 2.1 Product perspective

CampusFeed is a standalone system with no integration to the college's existing student information system. Students self-register and declare their own department, level and gender; the registration number is mandatory but is not verified against college records (see assumption A2).

### 2.2 Stakeholders and user roles

| Role | Description | Default publishing scope | Authorized maximum scope |
| --- | --- | --- | --- |
| Super Admin | Manages admins, departments and units. Sees everything. Views the Prediction Review panel. | All students | Anyone |
| Department Admin | One per department (ICT, EE, Business/Accounting, Mechanical, Civil). | Own department, all levels, all genders | Own department only |
| Unit/Office Admin | Dean of Students, Finance, Principal, Student Association, etc. Each unit may define its own default audience. | The unit's default audience (initially all students) | All students (any department, level, gender) |
| Student | Read-only personalized feed; manages own profile. | n/a | n/a |

Other stakeholders: the project supervisor/assessor (reads this SRS and watches the demo) and the developer.

### 2.3 Departments, levels, genders

- **Departments (5):** ICT (`ICT`), Electrical Engineering (`EE`), Business/Accounting (`BUS`), Mechanical (`MECH`), Civil/Building (`CIVIL`).
- **Levels (7):** `VETA`, `L4`, `L5`, `L6`, `L7-1`, `L7-2`, `L8`. Diploma = L4/L5/L6; Degree = L7-1/L7-2/L8. VETA applies to all departments.
- **Genders:** `MALE`, `FEMALE`.

### 2.4 The audience-matching rule

A post has a target audience with three optional fields (department, level, gender), each **single-valued**. A student **matches** if, for every field that is non-null, the field equals the student's value. All three null means every student.

Example: target `{department: ICT, level: L5, gender: null}` is seen by all ICT Level 5 students, male and female, and by no one else.

A student sees a post only if (a) the audience matches them, **and** (b) the post is published, not archived and not expired, **and** (c) the author was authorized to publish to that audience (enforced at publish time and re-checked at read time as defense in depth, see FR-FEED-05).

### 2.5 Operating environment

Developer laptop: HP EliteBook 840, 24 GB RAM, no GPU, running Linux. Development versions: Java 21, Python 3.10 (virtual environment), current Node LTS. All four services run concurrently. Target runtime: Linux containers via Docker Compose; modern evergreen browsers.

### 2.6 Constraints

- 1-month timeline; single developer who is learning most of the stack.
- No GPU; ML must train in seconds on CPU.
- Public GitHub repository: no secrets and no real student data in the repository.
- ML limited to scikit-learn TF-IDF + Logistic Regression (no deep learning, embeddings or LLM in the product).

### 2.7 Assumptions

| ID | Assumption |
| --- | --- |
| A1 | Admin accounts are created only by the Super Admin; there is no self-registration for admins. |
| A2 | Students self-declare department, level, gender and registration number; the system does not verify them against college records. |
| A3 | A user has exactly one role. |
| A4 | All posts are written in English. |
| A5 | Each post targets at most one department, one level and one gender (single-valued). Multi-select audiences are future work. |
| A6 | The developer labels the dataset personally. |
| A7 | Demo scale: hundreds of students, hundreds of posts. |

## 3. Functional Requirements

### 3.1 Registration, login and sessions (FR-AUTH)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-AUTH-01 | A visitor can self-register as a Student by supplying email, password (at least 8 characters), full name, **registration number (mandatory)**, department, level and gender. | MUST |
| FR-AUTH-02 | Registration with an already-used email or registration number returns HTTP 409 and creates no account. | MUST |
| FR-AUTH-03 | Passwords are stored only as BCrypt hashes; plaintext or reversible values never appear in the database or logs. | MUST |
| FR-AUTH-04 | `POST /api/auth/login` with valid credentials returns a signed JWT containing user id, role and expiry (default 60 minutes, configurable). | MUST |
| FR-AUTH-05 | Login with wrong credentials returns 401 with a generic message that does not reveal whether the email exists. | MUST |
| FR-AUTH-06 | A request to a protected endpoint without a valid token returns 401; with a valid token but insufficient role returns 403. | MUST |
| FR-AUTH-07 | `GET /api/auth/me` returns the authenticated user's id, name, role, department, level and gender. | MUST |
| FR-AUTH-08 | Disabled accounts cannot log in and existing tokens of disabled accounts are rejected. | SHOULD |
| FR-AUTH-09 | The Angular app redirects unauthenticated users to the login page and role-restricted routes to a "not allowed" page. | MUST |

### 3.2 Student profile (FR-PROF)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-PROF-01 | A student can view and update full name, department, level and gender. The registration number is read-only after registration. | MUST |
| FR-PROF-02 | Department and level must reference existing records; invalid values return 400 with field errors. | MUST |
| FR-PROF-03 | Profile changes affect the very next feed request (no stale cache). | MUST |

### 3.3 Admin and role management (FR-ADM)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-ADM-01 | A Super Admin account exists after first startup, created from environment variables (never hard-coded in the repository). | MUST |
| FR-ADM-02 | Super Admin can create Department Admin (exactly one department required), Unit Admin (exactly one unit required) and Super Admin accounts. | MUST |
| FR-ADM-03 | At most one **active** Department Admin per department; creating a second returns 409. | MUST |
| FR-ADM-04 | Super Admin can change a user's role/assignment and enable or disable accounts. | MUST |
| FR-ADM-05 | The system prevents disabling or demoting the last active Super Admin. | MUST |
| FR-ADM-06 | Super Admin can list, create and rename departments; deleting a department referenced by users or posts is rejected (409). | SHOULD |
| FR-ADM-07 | Super Admin can create and edit Units, each with an optional default audience (department/level/gender, all nullable). | MUST |
| FR-ADM-08 | Non-super-admins calling any `/api/admin/**` endpoint receive 403. | MUST |

### 3.4 News and adverts (FR-POST)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-POST-01 | An admin can create a post of type `NEWS` or `ADVERT` with title (1-150 characters) and body (1-5000 characters). | MUST |
| FR-POST-02 | Adverts may carry an optional `expiresAt`; news posts do not expire. | MUST |
| FR-POST-03 | Each post stores `author` and `targetAudience` as separate data. | MUST |
| FR-POST-04 | The target audience has optional department, level and gender; all null means all students. | MUST |
| FR-POST-05 | The server rejects (403) any post whose audience falls outside the author's authorized scope, regardless of what the UI sent. | MUST |
| FR-POST-06 | A post is published immediately on successful creation (status `PUBLISHED`). | MUST |
| FR-POST-07 | The author (or a Super Admin) may edit title, body and `expiresAt` after publishing. The audience is immutable after publishing. | MUST |
| FR-POST-08 | The author (or a Super Admin) can archive a post; archived posts disappear from all feeds. | MUST |
| FR-POST-09 | Admins can list their own posts (paginated); Super Admin can list all posts. | MUST |

### 3.5 AI-assisted targeting, two-stage (FR-AI)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-AI-01 | **Stage 1:** the backend computes the default scope from the author's role: Dept Admin = `{department: own}`; Unit Admin = the unit's default audience; Super Admin = all students. | MUST |
| FR-AI-02 | An admin can request a suggestion by submitting title + body to `POST /api/ai/suggest-audience`. | MUST |
| FR-AI-03 | The backend calls the ML service with `title + " " + body`; the ML service returns, for each classifier, a label and a confidence in [0,1]. | MUST |
| FR-AI-04 | **Stage 2:** a classifier's prediction is *applied* only if its label is not `NONE` and its confidence is at least the threshold (default 0.70, configurable via property, not hard-coded). | MUST |
| FR-AI-05 | The ML prediction may only fill audience fields that are **null** in the default scope. It never overrides or widens the default scope. | MUST |
| FR-AI-06 | If the ML service is unreachable, times out (2 s) or errors, the suggestion equals the default scope, `mlAvailable=false` is returned, and the admin can still publish. | MUST |
| FR-AI-07 | The admin UI shows the default scope, each classifier's label + confidence + "applied/ignored", and the final suggested audience. | MUST |
| FR-AI-08 | The admin can edit department/level/gender before publishing, but only to values inside their authorized scope (UI restricts; server enforces per FR-POST-05). | MUST |
| FR-AI-09 | Every suggestion request is persisted as a `ClassificationPrediction`. | MUST |
| FR-AI-10 | The AI never publishes or changes a post by itself; publishing requires an explicit admin action. | MUST |
| FR-AI-11 | The ML service returns the top contributing terms for each prediction, shown in the UI as "why". | SHOULD |

### 3.6 Override and correction storage (FR-OVR)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-OVR-01 | When publishing with a `predictionId`, the backend compares the published audience to the suggested audience. | MUST |
| FR-OVR-02 | If they differ, a `Correction` is stored containing post text, AI level/gender labels and confidences, the corrected (final) level/gender labels, `levelChanged`/`genderChanged` flags, author and timestamp. | MUST |
| FR-OVR-03 | The prediction is linked to the resulting post. | MUST |
| FR-OVR-04 | Corrections are **not** used for automatic retraining in v1 (future work). | MUST |
| FR-OVR-05 | Super Admin can export corrections as CSV in the same column format as the training dataset. | SHOULD |

### 3.7 Personalized feed (FR-FEED)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-FEED-01 | `GET /api/feed` returns only `PUBLISHED`, non-archived, non-expired posts whose audience matches the logged-in student (section 2.4). | MUST |
| FR-FEED-02 | Results are ordered newest first and paginated (default size 10, max 50). | MUST |
| FR-FEED-03 | The feed can be filtered by `type` (NEWS/ADVERT). | SHOULD |
| FR-FEED-04 | A student requesting a post outside their audience gets 404 (existence is not revealed). | MUST |
| FR-FEED-05 | The feed excludes posts whose author is disabled, or (for Dept Admin authors) whose target department differs from the author's department. | SHOULD |
| FR-FEED-06 | Each feed item shows title, body, type, author display name and unit/department, and publish time. | MUST |

### 3.8 Prediction Review panel (FR-REV)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-REV-01 | Only Super Admin can access review endpoints and the review page. | MUST |
| FR-REV-02 | The panel lists predictions with: post title, author, AI level/gender label + confidence, applied/ignored, suggested audience, published audience, overridden yes/no. | MUST |
| FR-REV-03 | The panel shows an **override rate** (overridden posts divided by published posts that had a prediction), overall and per classifier, plus a count of ML-fallback events. | MUST |
| FR-REV-04 | The list can be filtered to overridden-only and by date range. | SHOULD |
| FR-REV-05 | The panel shows the current model version, test metrics and top feature words per class (from the ML service `/model-info`). | SHOULD |

### 3.9 Seed data (FR-SEED)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-SEED-01 | A Flyway migration inserts roles, the 5 departments and the 7 levels. | MUST |
| FR-SEED-02 | On startup, if no Super Admin exists, one is created from `SEED_SUPERADMIN_EMAIL` / `SEED_SUPERADMIN_PASSWORD`. | MUST |
| FR-SEED-03 | A `demo` Spring profile loads fake sample units, admins, about 60 students across all department/level/gender combinations, and about 20 posts of varied audiences. | MUST |
| FR-SEED-04 | Seeding is idempotent: restarting does not create duplicates. | MUST |

### 3.10 ML service (FR-ML)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-ML-01 | A reproducible `train.py` reads the labeled CSV, trains both classifiers with a fixed random seed, and writes model files and a metrics report. | MUST |
| FR-ML-02 | `POST /predict` accepts `{text}` (1-10,000 characters) and returns label, confidence and per-class probabilities for both classifiers plus the model version. | MUST |
| FR-ML-03 | Models load once at service startup, not per request. | MUST |
| FR-ML-04 | `GET /health` reports whether models are loaded. | MUST |
| FR-ML-05 | `GET /model-info` returns version, training date, dataset size, metrics and top features per class. | SHOULD |
| FR-ML-06 | `/predict` requires the shared header `X-Internal-Key`; missing or invalid returns 401. | MUST |

## 4. External Interfaces

### 4.1 Conventions

- All APIs are JSON over HTTP. Authenticated calls send `Authorization: Bearer <jwt>`.
- Standard error body: `{ timestamp, status, error, message, path, fieldErrors: [{ field, message }] }`.
- Pagination query: `page` (0-based) and `size`. Paged response: `{ content, page, size, totalElements, totalPages }`.
- Level codes in all APIs are exactly: `VETA, L4, L5, L6, L7-1, L7-2, L8`.

### 4.2 Frontend to Backend

| # | Method and path | Auth | Request | Response |
| --- | --- | --- | --- | --- |
| 1 | `POST /api/auth/register` | Public | `{email, password, fullName, registrationNumber, departmentId, levelCode, gender}` | 201 `UserDto`; 409 duplicate; 400 validation |
| 2 | `POST /api/auth/login` | Public | `{email, password}` | 200 `{accessToken, tokenType, expiresIn, user}`; 401 |
| 3 | `GET /api/auth/me` | Any logged in | none | `UserDto` |
| 4 | `GET /api/meta/departments` | Public | none | `[{id, code, name}]` |
| 5 | `GET /api/meta/levels` | Public | none | `[{code, displayName, category}]` |
| 6 | `GET /api/students/me/profile` | STUDENT | none | `{fullName, departmentId, levelCode, gender, registrationNumber}` |
| 7 | `PUT /api/students/me/profile` | STUDENT | `{fullName, departmentId, levelCode, gender}` | 200 profile |
| 8 | `GET /api/feed?page&size&type` | STUDENT | none | Paged `PostDto` |
| 9 | `GET /api/posts/{id}` | STUDENT (if audience matches), author, SUPER_ADMIN | none | `PostDto`; 404 |
| 10 | `POST /api/ai/suggest-audience` | DEPT_ADMIN, UNIT_ADMIN, SUPER_ADMIN | `{title, body}` | see 4.4 |
| 11 | `POST /api/posts` | DEPT_ADMIN, UNIT_ADMIN, SUPER_ADMIN | see 4.5 | 201 `PostDto`; 403 out of scope |
| 12 | `GET /api/posts/mine?page&size` | Admins | none | Paged `PostDto` (SUPER_ADMIN: all posts) |
| 13 | `PUT /api/posts/{id}` | Author, SUPER_ADMIN | `{title, body, expiresAt?}` | 200 `PostDto` |
| 14 | `POST /api/posts/{id}/archive` | Author, SUPER_ADMIN | none | 204 |
| 15 | `GET /api/admin/users?role&page&size` | SUPER_ADMIN | none | Paged `UserDto` |
| 16 | `POST /api/admin/users` | SUPER_ADMIN | `{email, fullName, temporaryPassword, role, departmentId?, unitId?}` | 201 `UserDto`; 409 |
| 17 | `PATCH /api/admin/users/{id}` | SUPER_ADMIN | `{role?, departmentId?, unitId?, enabled?}` | 200 `UserDto` |
| 18 | `GET/POST/PUT /api/admin/departments` | SUPER_ADMIN | `{code, name}` | `DepartmentDto` |
| 19 | `GET/POST/PUT /api/admin/units` | SUPER_ADMIN | `{name, defaultDepartmentId?, defaultLevelCode?, defaultGender?}` | `UnitDto` |
| 20 | `GET /api/review/predictions?page&size&overriddenOnly&from&to` | SUPER_ADMIN | none | Paged `ReviewRowDto` |
| 21 | `GET /api/review/metrics` | SUPER_ADMIN | none | see 4.6 |
| 22 | `GET /api/review/model-info` | SUPER_ADMIN | none | Proxy of ML `/model-info` |
| 23 | `GET /api/review/corrections/export` | SUPER_ADMIN | none | CSV (SHOULD) |

### 4.3 Backend to ML service (internal network only)

| Method and path | Auth | Request | Response |
| --- | --- | --- | --- |
| `POST /predict` | `X-Internal-Key` | `{"text": "..."}` | see example below |
| `GET /health` | none | none | `{status, model_loaded, model_version}` |
| `GET /model-info` | `X-Internal-Key` | none | `{version, trained_at, dataset_rows, level:{metrics, top_features}, gender:{metrics, top_features}}` |

`/predict` response example:

```
{
  "model_version": "2026-11-20-a1b2",
  "level":  { "label": "L5", "confidence": 0.83,
              "probabilities": { "NONE": 0.05, "L5": 0.83, "L6": 0.04 },
              "top_terms": ["lvl5", "diploma", "field"] },
  "gender": { "label": "NONE", "confidence": 0.91,
              "probabilities": { "NONE": 0.91, "MALE": 0.04, "FEMALE": 0.05 },
              "top_terms": [] }
}
```

### 4.4 POST /api/ai/suggest-audience response

```
{
  "predictionId": 412,
  "defaultScope":      { "departmentId": 1, "levelCode": null, "gender": null },
  "level":  { "label": "L5", "confidence": 0.83, "applied": true },
  "gender": { "label": "FEMALE", "confidence": 0.55, "applied": false },
  "suggestedAudience": { "departmentId": 1, "levelCode": "L5", "gender": null },
  "threshold": 0.70,
  "modelVersion": "2026-11-20-a1b2",
  "mlAvailable": true
}
```

### 4.5 POST /api/posts request

```
{
  "type": "NEWS",
  "title": "Level 5 field placement briefing",
  "body": "...",
  "expiresAt": null,
  "target": { "departmentId": 1, "levelCode": "L5", "gender": null },
  "predictionId": 412
}
```

### 4.6 GET /api/review/metrics response

```
{
  "totalPredictions": 58, "publishedWithPrediction": 51,
  "overriddenPosts": 9, "overrideRate": 0.176,
  "levelOverrideRate": 0.12, "genderOverrideRate": 0.06,
  "mlFallbackCount": 2, "avgLevelConfidence": 0.74, "avgGenderConfidence": 0.81
}
```

### 4.7 User interface (summary)

- **Student:** Login, Register, Feed (paged list), Profile.
- **Admin:** My Posts, Create Post (title/body/type, "Suggest audience" button, suggestion panel, editable audience dropdowns, Publish).
- **Super Admin:** everything above plus Users, Departments, Units, Prediction Review.

## 5. Non-Functional Requirements

### 5.1 Performance

| ID | Requirement |
| --- | --- |
| NFR-PERF-01 | Feed first page: p95 under 500 ms with 5,000 students and 2,000 posts on the development laptop. |
| NFR-PERF-02 | ML `/predict`: p95 under 300 ms per request. |
| NFR-PERF-03 | The backend waits at most 2 s for the ML service before falling back (FR-AI-06). |
| NFR-PERF-04 | Feed filter columns are indexed (section 7). |

### 5.2 Usability

| ID | Requirement |
| --- | --- |
| NFR-USE-01 | Responsive layout usable at phone width (students will mostly use phones). |
| NFR-USE-02 | An admin can create and publish a post with AI suggestion in 5 interactions or fewer. |
| NFR-USE-03 | Validation errors are shown next to the field that caused them. |
| NFR-USE-04 | The AI suggestion is clearly labeled as a suggestion, with confidence and an obvious way to edit. |

### 5.3 Security

| ID | Requirement |
| --- | --- |
| NFR-SEC-01 | BCrypt password hashing; JWT signed with a secret supplied by environment variable (at least 32 characters). |
| NFR-SEC-02 | Authorization is enforced **server-side** on every endpoint; hiding buttons in Angular is only UX. |
| NFR-SEC-03 | CORS allows only the configured frontend origin. |
| NFR-SEC-04 | All request bodies are validated (Bean Validation); JPA parameterized queries only (no string-concatenated SQL). |
| NFR-SEC-05 | The ML service is reachable only from the backend (Docker internal network) and requires `X-Internal-Key`. |
| NFR-SEC-06 | No secrets in Git: `.env` is git-ignored; `.env.example` documents variables. |
| NFR-SEC-07 | Error responses never expose stack traces or SQL. |
| NFR-SEC-08 | The repository contains no real student data; the dataset is anonymized (names, phone numbers, emails, registration numbers removed). |

### 5.4 Scalability and reliability

| ID | Requirement |
| --- | --- |
| NFR-SCAL-01 | Backend is stateless (JWT), so multiple instances could run behind a load balancer. |
| NFR-SCAL-02 | ML service is stateless; models are loaded read-only at start. |
| NFR-SCAL-03 | All list endpoints are paginated. |
| NFR-REL-01 | An ML outage never blocks publishing (graceful degradation). |

### 5.5 Maintainability

| ID | Requirement |
| --- | --- |
| NFR-MAINT-01 | Layered backend (controller, service, repository), DTOs at the API boundary; entities are never returned directly. |
| NFR-MAINT-02 | Schema changes only through versioned Flyway migrations. |
| NFR-MAINT-03 | Automated tests: backend authorization and audience-matching tests; ML prediction smoke test. |

## 6. System Architecture

### 6.1 Components

| Component | Port | Responsibility |
| --- | --- | --- |
| Angular SPA (nginx in final build) | 4200 (dev) / 80 | User interface. Calls only the Spring Boot API. |
| Spring Boot API | 8080 | Authentication, authorization, business rules (default scope, threshold, audience validation), persistence, calls ML service. |
| MySQL | 3306 | All persistent data. |
| FastAPI ML service | 8000 | Classifies text (level and gender). No business rules, no database. |

```mermaid
flowchart LR
    B[Browser] -->|static files| F[Angular SPA]
    F -->|REST JSON + Bearer JWT| S[Spring Boot API :8080]
    S -->|JDBC / JPA| M[(MySQL :3306)]
    S -->|HTTP JSON + X-Internal-Key, 2s timeout| ML[FastAPI ML service :8000]
```

### 6.2 How the pieces talk

- **Angular to Spring Boot:** REST/JSON via `HttpClient`; an HTTP interceptor attaches the JWT. Angular never talks to the ML service or database.
- **Spring Boot to MySQL:** Spring Data JPA over JDBC; Flyway runs migrations at startup.
- **Spring Boot to FastAPI:** Spring's `RestClient`, 2-second timeout, shared secret header `X-Internal-Key`. The backend owns all business logic; the ML service only classifies text.
- **Inside Docker Compose,** services reach each other by service name (`mysql`, `ml-service`, `backend`), not `localhost`.

### 6.3 Publish flow (core sequence)

| Step | From to To | Action |
| --- | --- | --- |
| 1 | Admin (Angular) to Spring Boot | `POST /api/ai/suggest-audience` with title and body. |
| 2 | Spring Boot | Stage 1: compute default scope from the author's role. |
| 3 | Spring Boot to FastAPI | `POST /predict` with the text. |
| 4 | FastAPI to Spring Boot | Level and gender labels with confidences. |
| 5 | Spring Boot | Stage 2: apply a prediction if confidence is at least the threshold, label is not NONE, and the field is null in the default scope. |
| 6 | Spring Boot to MySQL | Insert `classification_prediction`; return suggestion with `predictionId`. |
| 7 | Admin (Angular) | Reviews the suggestion and edits the audience if desired. |
| 8 | Admin to Spring Boot | `POST /api/posts` with target and `predictionId`. |
| 9 | Spring Boot | Validate that the target is inside the author's authorized scope (else 403). |
| 10 | Spring Boot to MySQL | In one transaction: insert post, link prediction, insert correction only if target differs from suggestion. |

### 6.4 Technology choices and justification

| Choice | Why |
| --- | --- |
| Angular (standalone components) | Opinionated structure (routing, forms, HTTP, guards, interceptors built in) means fewer library decisions while learning. |
| Spring Boot (Java 21) + Spring Security + JWT | Industry-standard stack; the authority model maps directly to the four roles; stateless JWT keeps the SPA simple. |
| MySQL + Flyway | Relational model fits users, posts and audiences. **Recommendation: Flyway with `spring.jpa.hibernate.ddl-auto=validate`** rather than JPA auto-DDL. Auto-DDL is faster on day one but hides the schema, cannot version seed data and teaches less. Flyway forces deliberate schema design, and Hibernate `validate` catches entity/schema mismatches at startup. |
| FastAPI + scikit-learn (Python 3.10) | Minimal code to serve a model; automatic `/docs` page for testing; Pydantic validation. |
| Docker + Compose | One-command reproducible environment and a good demo story. |
| Separate ML microservice | Language boundary (Python ML, Java backend). A tiny service is the simplest honest way to use scikit-learn from Spring. |

### 6.5 Docker Compose vs. native development

The 24 GB of RAM is more than enough to run everything in containers. The real problem is **friction** (rebuild times, debugging, hot reload), not memory.

| Service | Weeks 1-3 (development) | Week 4 (integration/demo) | Reason |
| --- | --- | --- | --- |
| MySQL | **Compose from day 1** | Compose | Nothing to install, easy to reset (`down -v`), persistent via a named volume. Good first Docker lesson. |
| Spring Boot | Native (`./mvnw spring-boot:run` or IDE) | Compose (multi-stage Dockerfile) | Debugger, instant restarts, clear stack traces. |
| FastAPI ML | Native in a Python venv (`uvicorn --reload`) | Compose | Fast iteration while training and tuning; containerize once stable. |
| Angular | Native (`ng serve`) | Compose: production build served by nginx | `ng serve` in a container is slow and pointless; the demo uses built static files. |

Rule of thumb: containerize things that are stable and stateful first; keep things you edit every five minutes native until Week 4. This matches the Docker-friction risk mitigation (start with MySQL only, add services incrementally).

### 6.6 Repository layout (monorepo)

```
campusfeed/
  backend/            Spring Boot (Maven)
  frontend/           Angular
  ml-service/         FastAPI + training code
    data/             anonymized labeled CSV
    models/           joblib artifacts
    reports/          metrics, confusion matrices, top features
  docker-compose.yml
  .env.example
  docs/SRS.md, docs/LEARNING_PLAN.md
  README.md
```

## 7. Data Model

### 7.1 Relationships

| Entity A | Relationship | Entity B |
| --- | --- | --- |
| Role | one-to-many | User (each user has one role) |
| Department | one-to-many | User (students and department admins) |
| Level | one-to-many | User (students) |
| Unit | one-to-many | User (unit admins) |
| User | one-to-many | Post (author) |
| Department / Level | one-to-many (optional) | Post (target audience) |
| User | one-to-many | ClassificationPrediction (requester) |
| Post | one-to-one (optional) | ClassificationPrediction |
| ClassificationPrediction | one-to-one (optional) | Correction |
| User | one-to-many | Correction (who corrected) |

```mermaid
erDiagram
    ROLE ||--o{ USER : has
    DEPARTMENT ||--o{ USER : "belongs to"
    LEVEL ||--o{ USER : "enrolled at"
    UNIT ||--o{ USER : staffs
    USER ||--o{ POST : authors
    DEPARTMENT ||--o{ POST : "targeted by"
    LEVEL ||--o{ POST : "targeted by"
    USER ||--o{ CLASSIFICATION_PREDICTION : requests
    POST ||--o| CLASSIFICATION_PREDICTION : "linked to"
    CLASSIFICATION_PREDICTION ||--o| CORRECTION : "may produce"
    USER ||--o{ CORRECTION : makes
```

### 7.2 Design decisions (JPA-focused)

- **Lookup tables for `roles`, `departments`, `levels`**, not Java enums, because they are data (a new department needs no code change). **Gender stays an enum** (`MALE`/`FEMALE`): `@Enumerated(EnumType.STRING)`, never `ORDINAL`, which breaks if values are reordered.
- **Level `code` is the natural key shared with the ML labels** (`L7-1`, ...), so no mapping layer sits between ML output and the database.
- **Nullable audience columns mean wildcard.** `NULL` in `target_department_id` means any department. The feed query is `(p.target_department_id IS NULL OR p.target_department_id = :dept) AND ...`.
- **`TargetAudience` is an `@Embeddable`** stored as three columns inside `posts`. It is still a first-class concept in code (reused by the unit default audience and predictions) but avoids a join on the hottest query.
- **News and Advert share one `posts` table** with a `type` column and optional `expires_at`. They have nearly identical fields; two tables or JPA inheritance would add complexity for no benefit.
- **One role per user** (`users.role_id`), per assumption A3.
- All `@ManyToOne` associations are `FetchType.LAZY`; list queries use DTO projections or `JOIN FETCH` to avoid the N+1 problem.
- Timestamps are UTC `DATETIME(6)` (`Instant` in Java). Charset `utf8mb4`, engine InnoDB.
- Rules SQL cannot express (a student must have department, level, gender and registration number; a dept admin must have a department) are enforced in the service layer.

### 7.3 Entities

#### roles

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK, auto-increment |
| name | VARCHAR(30) | UNIQUE, NOT NULL (SUPER_ADMIN, DEPT_ADMIN, UNIT_ADMIN, STUDENT) |

#### departments

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK |
| code | VARCHAR(10) | UNIQUE, NOT NULL (ICT, EE, BUS, MECH, CIVIL) |
| name | VARCHAR(100) | NOT NULL |

#### levels

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK |
| code | VARCHAR(10) | UNIQUE, NOT NULL (VETA, L4, L5, L6, L7-1, L7-2, L8) |
| display_name | VARCHAR(50) | NOT NULL |
| category | ENUM('VETA','DIPLOMA','DEGREE') | NOT NULL |

#### units

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK |
| name | VARCHAR(100) | UNIQUE, NOT NULL |
| default_department_id | BIGINT | FK to departments, NULL |
| default_level_id | BIGINT | FK to levels, NULL |
| default_gender | ENUM('MALE','FEMALE') | NULL |

#### users

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(100) | NOT NULL (BCrypt) |
| full_name | VARCHAR(120) | NOT NULL |
| registration_number | VARCHAR(40) | UNIQUE; **required for students** (enforced in service layer); NULL for admins |
| role_id | BIGINT | FK to roles, NOT NULL |
| department_id | BIGINT | FK to departments, NULL (required for STUDENT, DEPT_ADMIN) |
| level_id | BIGINT | FK to levels, NULL (required for STUDENT) |
| gender | ENUM('MALE','FEMALE') | NULL (required for STUDENT) |
| unit_id | BIGINT | FK to units, NULL (required for UNIT_ADMIN) |
| enabled | BOOLEAN | NOT NULL, default true |
| created_at, updated_at | DATETIME(6) | NOT NULL |

Indexes: `uk_users_email`, `uk_users_registration_number`, `idx_users_dept_level_gender (department_id, level_id, gender)`.

#### posts

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK |
| type | ENUM('NEWS','ADVERT') | NOT NULL |
| title | VARCHAR(150) | NOT NULL |
| body | TEXT | NOT NULL |
| author_id | BIGINT | FK to users, NOT NULL |
| target_department_id | BIGINT | FK to departments, NULL = any |
| target_level_id | BIGINT | FK to levels, NULL = any |
| target_gender | ENUM('MALE','FEMALE') | NULL = any |
| status | ENUM('PUBLISHED','ARCHIVED') | NOT NULL |
| published_at | DATETIME(6) | NOT NULL |
| expires_at | DATETIME(6) | NULL (adverts) |
| created_at, updated_at | DATETIME(6) | NOT NULL |

Indexes: `idx_posts_feed (status, published_at DESC)`, `idx_posts_target (target_department_id, target_level_id, target_gender)`, `idx_posts_author (author_id)`.

#### classification_predictions (one row per suggestion request)

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK |
| author_id | BIGINT | FK to users, NOT NULL |
| post_id | BIGINT | FK to posts, UNIQUE, NULL until published |
| input_text | TEXT | NOT NULL (title + " " + body) |
| default_department_id / default_level_id / default_gender | FK / FK / ENUM | NULL; snapshot of Stage 1 |
| level_label | VARCHAR(10) | NULL if ML unavailable |
| level_confidence | DECIMAL(5,4) | NULL |
| level_applied | BOOLEAN | NOT NULL |
| gender_label | VARCHAR(10) | NULL if ML unavailable |
| gender_confidence | DECIMAL(5,4) | NULL |
| gender_applied | BOOLEAN | NOT NULL |
| suggested_department_id / suggested_level_id / suggested_gender | FK / FK / ENUM | NULL; the final suggestion |
| threshold_used | DECIMAL(3,2) | NOT NULL |
| model_version | VARCHAR(40) | NULL |
| ml_available | BOOLEAN | NOT NULL |
| created_at | DATETIME(6) | NOT NULL |

#### corrections (only when the admin changed the suggestion)

| Field | Type | Constraints |
| --- | --- | --- |
| id | BIGINT | PK |
| prediction_id | BIGINT | FK to classification_predictions, UNIQUE, NOT NULL |
| post_id | BIGINT | FK to posts, NOT NULL |
| post_text | TEXT | NOT NULL (copy, so it survives later edits) |
| ai_level_label / ai_gender_label | VARCHAR(10) | NULL |
| ai_level_confidence / ai_gender_confidence | DECIMAL(5,4) | NULL |
| corrected_level_label | VARCHAR(10) | NOT NULL (NONE or a level code) |
| corrected_gender_label | VARCHAR(10) | NOT NULL (NONE, MALE, FEMALE) |
| level_changed / gender_changed / department_changed | BOOLEAN | NOT NULL |
| corrected_by | BIGINT | FK to users, NOT NULL |
| created_at | DATETIME(6) | NOT NULL |

**Override definition.** A post is *overridden* if and only if its published audience differs from the `suggested_*` fields of its linked prediction. **Override rate** = overridden posts divided by published posts that have a linked prediction. A low-confidence prediction that was ignored and then manually chosen by the admin counts as an override of the *suggestion*, but the raw AI label and confidence are retained so such cases can be analyzed separately.

## 8. AI/ML Component Specification

### 8.1 Role in the product

The AI is **assistive**. It answers only: "does this text want to narrow the audience by level and/or by gender?" Department is never predicted; it comes from the author's role.

### 8.2 The two classifiers

|  | Level classifier | Gender classifier |
| --- | --- | --- |
| Classes | `NONE, VETA, L4, L5, L6, L7-1, L7-2, L8` | `NONE, MALE, FEMALE` |
| Input | `title + " " + body` (string) | same |
| Output | label, confidence (max class probability), all probabilities | same |
| Pipeline | `TfidfVectorizer` then `LogisticRegression(class_weight='balanced')` | same |

**Vectorizer settings (and why):**

- `ngram_range=(1,2)` captures phrases such as "female students"; `min_df=2` ignores one-off words; `sublinear_tf=True` damps repeated words.
- **Do NOT use `stop_words='english'`.** scikit-learn's English stop-word list contains *he, she, her, his, herself, himself*, which would delete exactly the gender cues the model needs.
- **The default `token_pattern` drops single-character tokens,** so the "6" in "Level 6" would vanish. Fix: a small, explainable normalization function (passed as `preprocessor`) that rewrites level mentions to single tokens before vectorizing, for example "level 6", "NTA 6", "L6" become `lvl6`; "7-1", "7.1" become `lvl7_1`; "veta" becomes `lvlveta`. The rule list lives in one documented file.

**Classifier settings:** `LogisticRegression(class_weight='balanced', max_iter=1000)`. Optionally tune `C` over {0.5, 1, 5, 10} using 5-fold stratified cross-validation on the training split only.

### 8.3 Dataset

- **Size:** about 330 labeled examples: about 30 per level class (about 240, including `NONE`) and about 30 per gender class (about 90). One CSV; every row carries both labels. Rows created for gender examples default to level `NONE`, so level `NONE` will exceed 30; this is acceptable and handled by `class_weight='balanced'`.
- **File:** `ml-service/data/campusfeed_labeled.csv`

| Column | Meaning |
| --- | --- |
| `id` | Integer row id |
| `text` | Title + body, anonymized |
| `level_label` | One of the 8 level classes |
| `gender_label` | `NONE`, `MALE` or `FEMALE` |
| `source` | `REAL` or `SYNTHETIC` |
| `notes` | Optional (ambiguity remarks; use `MULTI_LEVEL` for multi-level notices) |

- **Sources:** real college announcements (collected and anonymized by the developer: no names, phone numbers, emails or registration numbers) plus LLM-generated realistic examples that the developer reviews and hand-labels. The developer does all labeling.
- **Labeling rules (summary; full guide written in Week 1):** a label is non-`NONE` only when the text *explicitly restricts* who it is for ("all Level 6 students must...", "ladies' football try-outs"). A passing mention ("last year's Level 6 students did well") is `NONE`.
- **Multi-level notices (known limitation):** real college notices sometimes address several levels at once (for example "all Diploma students"). The single-valued design cannot represent these. They are labeled `NONE` with `MULTI_LEVEL` in `notes`, and their count is reported as evidence for the multi-select future work.
- **Hard negatives:** include texts that mention a level or gender without targeting it.
- **Leakage guard:** LLM-generated data tends to be repetitive. De-duplicate near-identical rows and make sure templated siblings do not straddle the train/test split.

### 8.4 Training and evaluation process

| Step | Action |
| --- | --- |
| 1 | Load CSV; run checks (no empty text, valid labels, class counts printed). |
| 2 | Stratified 80/20 split per classifier (`random_state=42`). |
| 3 | Fit pipeline on train; predict on test. |
| 4 | Report accuracy, per-class precision/recall/F1, macro-F1 and confusion matrix (CSV + image). |
| 5 | Report metrics separately for `REAL` rows in the test set when there are enough of them; synthetic-only scores overstate real-world performance. |
| 6 | Threshold sweep: for thresholds 0.50 to 0.90 report coverage (share of posts where the prediction is applied) and precision of applied predictions. Keep 0.70 as default unless the sweep justifies a change. |
| 7 | Extract the top 10 feature words per class (largest positive coefficients mapped through `get_feature_names_out()`). |
| 8 | Gender imbalance: train on all rows with balanced class weights first; also train a variant with `NONE` downsampled and keep whichever gives better `MALE`/`FEMALE` recall on the test set. |
| 9 | Save `level_model.joblib`, `gender_model.joblib` and `metadata.json` (version, trained_at, dataset hash, metrics, top features). |

With about 330 rows the test set is about 66 rows, so a class may have only about 6 test examples. Treat metrics as indicative, not precise, and say so in the report. Supplement with 5-fold cross-validation over the full dataset.

### 8.5 Target thresholds

| Metric | Target (v1) |
| --- | --- |
| Level classifier accuracy | at least 0.80 |
| Level macro-F1 | at least 0.75 |
| Gender classifier accuracy | at least 0.85 |
| Recall for `MALE` and `FEMALE` | at least 0.70 each |
| Precision of applied predictions at the chosen threshold | at least 0.85 |
| End-to-end override rate on demo posts | reported, no target (it is a measurement) |

Missing a target is not a failure of the project; it must be reported honestly with the confusion matrix and an analysis of the errors.

### 8.6 Confidence-threshold behavior

- Confidence is the highest class probability from `predict_proba`.
- Applied if and only if label is not `NONE` **and** confidence is at least the threshold (default 0.70, property `campusfeed.ai.confidence-threshold`).
- Below threshold: the prediction is ignored, the default scope stands, and the UI shows "ignored (low confidence)".
- Predicted `NONE`: no narrowing, regardless of confidence.
- Caveat to document: Logistic Regression probabilities on tiny datasets are not guaranteed to be well calibrated. The threshold sweep (8.4, step 6) is how this is checked honestly.

### 8.7 Combining the stages

```
default   = scope from author role                    (Stage 1)
suggested = default
if level.label != NONE and level.confidence >= T and default.level is null:
    suggested.level = level.label
if gender.label != NONE and gender.confidence >= T and default.gender is null:
    suggested.gender = gender.label
# department is never changed by ML
```

The AI can only **narrow**, never widen or override the author's scope.

### 8.8 Fallback behavior

ML unreachable, timeout, HTTP error or models not loaded: `suggested = default`, `mlAvailable=false`, and the event is counted for the review panel. Publishing is unaffected.

### 8.9 Explainability

- **Global:** top feature words per class, stored in `metadata.json`, served via `/model-info`, shown in the review panel.
- **Local (SHOULD):** per prediction, the top terms with the largest TF-IDF value times coefficient for the predicted class.
- Reported in the final write-up with a short interpretation: do the top words make sense, and do any suggest dataset artifacts?

### 8.10 Human-in-the-loop and future retraining

Every correction is stored as `{post_text, ai_prediction, corrected_label}` (FR-OVR-02) and is exportable in the training CSV format. **Retraining from corrections is future work** (section 13); v1 stores the data only.

## 9. Role-Based Access Control Matrix

Yes = allowed; No = denied; Own = only for own resources.

| Action | Anon | Student | Dept Admin | Unit Admin | Super Admin |
| --- | --- | --- | --- | --- | --- |
| Register as student | Yes | No | No | No | No |
| Login | Yes | Yes | Yes | Yes | Yes |
| View meta (departments, levels) | Yes | Yes | Yes | Yes | Yes |
| View/edit own profile | No | Yes | No | No | No |
| View personalized feed | No | Yes | No | No | No |
| View a post outside own audience | No | No | Own | Own | Yes |
| Request AI audience suggestion | No | No | Yes | Yes | Yes |
| Publish post to own department only | No | No | Yes | Yes | Yes |
| Publish post to other departments / all students | No | No | No | Yes | Yes |
| Edit title/body/expiry of a post | No | No | Own | Own | Yes (any) |
| Archive a post | No | No | Own | Own | Yes (any) |
| List posts | No | Feed only | Own | Own | Yes (all) |
| Create/modify admin accounts, roles, enable/disable users | No | No | No | No | Yes |
| Manage departments and units | No | No | No | No | Yes |
| View Prediction Review panel, metrics, model info | No | No | No | No | Yes |
| Export corrections | No | No | No | No | Yes |

## 10. Risks, Assumptions and Constraints

Assumptions: see section 2.7. Constraints: see section 2.6.

| # | Risk | Likelihood / Impact | Mitigation |
| --- | --- | --- | --- |
| R1 | **Week 2 (Spring Security + JWT + Angular auth) overruns.** Highest-risk week: many new concepts interact and errors are cryptic (401/403/CORS). | High / High | Get **one role (Student) working end-to-end first** (register, login, token, guarded page) before generalizing to four roles. Prove the backend with curl/Postman before touching Angular. Keep auth minimal: access token only, no refresh, no email verification. |
| R2 | **Dataset labeling takes longer than expected.** | High / High | Start in Week 1, label about 20 minutes per day. Use LLM-generated drafts that are reviewed and hand-labeled. Write the labeling guide first. Targets: 120 rows by end of Week 1, 260 by end of Week 2, 330 by mid-Week 3. |
| R3 | **Class imbalance** (most real posts target "all"). | High / Medium | Small label spaces, `class_weight='balanced'`, deliberately collected minority-class examples (about 30 per class), per-class metrics reported (not just accuracy), downsampled-NONE variant compared. |
| R4 | **Docker friction** consumes time. | Medium / Medium | MySQL-only Compose first; add services incrementally (section 6.5); keep app services native until Week 4. |
| R5 | Synthetic data inflates accuracy (repetitive LLM text, train/test leakage). | High / Medium | De-duplicate; real-vs-synthetic metric split; hard negatives; honest reporting. |
| R6 | Tiny test set makes metrics noisy. | High / Low | Report cross-validation as well; state the limitation. |
| R7 | Scope creep (extra features, UI polish). | Medium / High | Out-of-scope list (section 12) and a pre-agreed cut line. If behind, drop in this order: per-prediction explanations, corrections CSV export, feed type filter, unit-admin editing UI, department CRUD. |
| R8 | ML service downtime breaks publishing. | Low / Medium | Fallback (FR-AI-06); health check; tested explicitly. |
| R9 | Secrets or real student data pushed to the public repository. | Medium / High | `.env` git-ignored, `.env.example`, anonymized dataset (including registration numbers), review `git status` before each push; rotate anything that leaks. |
| R10 | Learning overload (five technologies in four weeks). | High / Medium | Learn, apply, checkpoint cycle; one small chunk at a time; prefer the simplest approach. |
| R11 | Tutorial/version mismatch (old Spring Security or Angular examples). | Medium / Medium | Use official documentation for the installed versions; debug with the exact error text and file. |
| R12 | Multi-level notices cannot be represented in single-valued audiences. | High / Low | Documented limitation; label as `NONE` with `MULTI_LEVEL`; count them; list multi-select as future work. |

## 11. Four-Week Milestone Plan

| Week | Theme | Exit criteria |
| --- | --- | --- |
| 1 | Foundations: MySQL in Docker, Flyway schema, Spring Boot skeleton, Angular skeleton, dataset labeling guide and first labels | Angular page lists departments/levels fetched from Spring Boot, which reads MySQL running in Compose; ER diagram done; at least 120 labeled rows. |
| 2 | Authentication and roles (highest risk) | Student can register, log in and view a guarded profile page; Super Admin can create a Department Admin; role-based guards in Angular and `@PreAuthorize` in Spring; at least 260 labeled rows. |
| 3 | Posts, feed, ML service | Admins create posts with manual audience; students see the correct filtered feed; dataset complete; both models trained and evaluated; FastAPI `/predict` works; backend `suggest-audience` integration with fallback. |
| 4 | Human-in-the-loop, review panel, full Docker, demo | Suggestion panel and overrides stored as corrections; Prediction Review panel with override rate; all four services run via Compose; README, tests, demo script, final metrics report. |

## 12. Out of Scope (v1)

- Chat or messaging
- Likes, comments, shares or any social interaction
- Image/file uploads or attachments
- Push notifications (mobile, browser or email)
- Real-time updates (WebSockets/SSE; the feed refreshes on request)
- Automated retraining of models
- Mobile app (responsive web only)
- Deep learning, embeddings or LLMs in the product
- Email verification, password reset, refresh tokens, social login
- Verifying student details (including registration numbers) against college records
- Multi-department / multi-level / multi-gender targeting (single-valued fields only)
- Post analytics, search, scheduling, draft workflow
- Internationalization (UI language switching)

## 13. Future Work

- Retraining loop from stored corrections, with a review/approve step and model versioning.
- Probability calibration (for example `CalibratedClassifierCV`) and per-class thresholds.
- Multi-label / multi-select audiences (for example "all Diploma students", "ICT and EE").
- Active learning: surface low-confidence posts to label next.
- Notifications and read-tracking.
- Admin-editable audience after publishing, with an audit trail.

## 14. Appendix A: Configuration Summary

| Variable | Used by | Purpose |
| --- | --- | --- |
| `MYSQL_ROOT_PASSWORD`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` | MySQL, backend | Database credentials |
| `JWT_SECRET`, `JWT_EXPIRY_MINUTES` | backend | Token signing and expiry |
| `SEED_SUPERADMIN_EMAIL`, `SEED_SUPERADMIN_PASSWORD` | backend | First Super Admin |
| `ML_SERVICE_URL`, `ML_INTERNAL_KEY` | backend, ML service | Service location and shared secret |
| `CAMPUSFEED_AI_CONFIDENCE_THRESHOLD` | backend | Default 0.70 |
| `FRONTEND_ORIGIN` | backend | CORS allow-list |

## 15. Appendix B: Decisions Log (v1.1)

| Topic | Decision |
| --- | --- |
| Audience model | Single-valued department, level and gender per post. |
| Unit admins | May publish to anyone; each unit has an editable default audience. |
| Registration number | Mandatory for students; unique; not verified. |
| Multi-level notices | Exist in real notices; not representable in v1; labeled NONE + MULTI_LEVEL. |
| Language | English only. |
| Published posts | Audience locked after publishing; title, body and expiry editable. |
| Gender class imbalance | Balanced class weights first; compare with downsampled-NONE variant. |
| Departments | ICT, EE, BUS, MECH, CIVIL. VETA applies to all departments. |
| Dataset in public repo | Anonymized dataset may be committed. |
| Runtime versions | Java 21, Python 3.10, Node LTS. |
