# CampusFeed project direction

**Decision addendum, 8 December 2026**

This addendum records the updated product direction agreed after SRS 1.1. Where it conflicts with SRS 1.1, this addendum takes precedence until the full SRS is revised.

**Implementation update, 8 December 2026:** Flyway V2 account/profile and post/audience tables, JPA mappings, and strict feed matching are implemented and V2 has been applied to the local database. Student-only registration, JWT login, role checks, and read/update profile endpoints are also implemented. The API has started successfully with Hibernate validating the mappings. Staff publishing, the authenticated feed endpoint, and frontend login/profile screens remain to be built.

## Product goal

CampusFeed gives each student a feed containing only published posts that match the audience selected for those posts. Staff remain responsible for approving the audience before publication. The backend applies the saved audience rules to every feed request.

## Audience fields

Each post can target:

- one department, or any department;
- one specific level (VETA, L4, L5, L6, L7-1, L7-2, L8), one study category (VETA, Diploma, Degree), or any level;
- hostel residents, non-hostel residents, or both;
- one gender, or any gender.

A post may choose a specific level **or** a study category, never both. A student profile stores their specific level; the level record supplies the category used to match group-wide posts. A null audience value means that field is unrestricted. If all audience fields are null, the notice is for **all students**, including students in every department, level, residence, and gender group.

Student residence is a profile field. In the first version it is self-declared, so the app must describe the value as student-provided rather than verified.

## AI role

The AI reads a post's title and body and suggests structured audience values. It can suggest any combination of department, level or study category, residence, and gender when the text makes the targeting clear. It returns a label and confidence for each field.

The model is a small neural text classifier using scikit-learn's `MLPClassifier` with TF-IDF features. It is an assistive model: staff review and confirm or edit its suggestion before publishing. Low-confidence or ambiguous fields remain unset for the staff member to decide. The model never publishes a post.

Level phrases are normalized to canonical labels before classification. For example, “Level 4”, “Level Four”, and “L4” map to `L4`; the surrounding sentence must indicate that the post is directed at those students, rather than merely mentioning the level.

The labeled dataset must include explicit targeting examples, incidental mentions, and examples for each audience field. Model metrics and changed suggestions are reported honestly; model confidence is not treated as a guarantee.

## Feed behavior

The first version uses strict audience eligibility, not engagement-based recommendations. For a student, the backend returns a post only when every non-null target field matches the student's profile, the post is published and active, and the author was authorized to publish it. Ranking eligible posts by urgency or personal interest is later work and cannot bypass audience eligibility.

## Delivery phases

### Phase 1: Backend and presentation foundation

- Flyway reference-data migration for roles, departments, and levels/categories.
- Read-only metadata endpoints.
- A simple Angular page that fetches and displays live metadata from the backend.
- Mentor checkpoint: explain the schema, migration, API contract, and frontend-to-backend request.

### Phase 2: Accounts and profiles

- Student profile including department, level, gender, and self-declared residence (schema, JPA mapping, and API implemented).
- Student registration/login with JWT authentication and student role checks (implemented; staff account setup remains).
- Mentor checkpoint: demonstrate registration/login and explain server-side access control.

### Phase 3: Posts and exact feed filtering

- Staff create and manage posts with an explicit target audience.
- Backend validates staff scope and filters the student's feed by profile (schema and repository query started; controller and authenticated identity still required).
- Mentor checkpoint: demonstrate both a matching student and a student excluded from a targeted post.

### Phase 4: Neural audience suggestions

- Labeled text dataset, level phrase normalization, training/evaluation report, and MLP model.
- Backend suggestion endpoint with confidence, explanation, staff review, correction storage, and a safe fallback.
- Mentor checkpoint: show the model's predictions, confidence, evaluation metrics, and an override.

### Phase 5: Complete frontend and demo polish

- Student feed and profile screens, staff post workflow with suggestion review, and admin review screen.
- End-to-end demo instructions and final limitations/metrics summary.

Build in small reviewable pieces. Each phase ends with a working demonstration and a short explanation of what was learned before the next phase begins.

## Phase 1 learning checklist

Learn these ideas while walking through the implementation:

1. **Relational database basics:** tables, primary keys, unique constraints, foreign keys, and why lookup data such as levels has a canonical code.
2. **Flyway and JPA:** Flyway creates the tables and inserts reference rows; JPA maps those rows to Java classes; Hibernate `validate` checks that the Java mapping matches the SQL schema.
3. **Spring request path:** controller receives an HTTP request, service holds the application step, repository reads rows, and a response DTO controls the JSON sent to the browser.
4. **Angular basics:** a standalone component owns its screen, `HttpClient` calls the API, signals hold values for display, and template loops render the API response.

Suggested videos for this phase:

- [Spring Boot Tutorial for Beginners, Amigoscode](https://www.youtube.com/watch?v=Cw0J6jYJtzw) — focus on REST endpoints, JPA entities, repositories, services, and controllers. The course uses a different database in parts; follow this project's MySQL and Flyway setup.
- [Angular 22 HttpClient and Signals, REST API walkthrough](https://www.youtube.com/watch?v=30TJvZYD9C8) — focus on calling a GET endpoint and rendering its response. We will use our own backend instead of the tutorial API.
