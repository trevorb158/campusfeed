# CampusFeed — Project Progress and Build Notes

**Updated:** 8 December 2026

**Target presentation/completion date:** 11 January 2027

**Purpose:** A living project record for the student team and mentor. This Markdown file is the current progress document; no new Word report was created for this update.

## 1. What CampusFeed is

CampusFeed is a college noticeboard for news and adverts. Staff prepare notices and select the intended audience. Students mostly use phones to read the feed. The backend will return only notices that are published, active, and eligible for the student's saved profile.

Notices may be:

- **Targeted:** restricted by one or more audience fields, such as ICT + Diploma + hostel residents.
- **For all students:** no audience restrictions are selected. Every student is eligible, regardless of department, level, residence, or gender.

An unset audience field means “any value is allowed for this field.” The matching rule combines selected restrictions with AND: if a post specifies a department, study group, residence, and gender, the student must match each selected field. An all-student notice has every audience field unset.

## 2. Product and AI approach

The project borrows the two-stage pattern used by recommendation systems:

1. **Eligibility filtering:** exact backend rules decide which notices a student may receive. This step is mandatory and always comes first.
2. **Optional ranking:** a later step may order eligible notices by urgency or student interests. Ranking can reorder eligible notices, but it must never make an ineligible notice appear. Engagement-based personalization is later work because the project does not yet have reliable student interaction data.

The first visible AI task will be **audience suggestion**. A small neural text classifier will read a notice title and body and suggest structured labels with confidence scores. The planned model is scikit-learn `MLPClassifier` with TF-IDF text features. Staff will confirm or edit suggestions before publishing. The AI will not publish notices or make the final access decision; the backend rules enforce delivery.

Level wording will be normalized before classification: “Level 4”, “Level Four”, and “L4” map to the canonical code `L4`. Training examples must distinguish actual targeting from an incidental mention, such as “Level 4 students should attend” versus “Level 4 is a prerequisite.” We will report held-out evaluation results and keep ambiguous/low-confidence fields for staff to decide.

## 3. What is implemented

### Foundation

- **Database reference data:** Flyway V1 creates roles, departments, and study levels, including canonical level codes and VETA/Diploma/Degree categories.
- **Metadata API:** Spring Boot exposes `GET /api/meta/departments` and `GET /api/meta/levels` using controller → service → repository → response DTO layers.
- **Simple frontend:** Angular loads the live catalogue and has loading, error, and refresh states.
- **Campus noticeboard presentation:** the page now uses plainer headings and a compact notice layout in place of the earlier large hero/card design.

### Next data layer started

- **Flyway V2** defines `users` and `posts`, with profile fields, author, status, timestamps, and audience restrictions. It has been applied successfully to the local MySQL database.
- JPA entities map accounts, profiles, posts, and the audience values.
- The feed repository query requires a published, non-expired, non-archived notice from an enabled author. Every selected target field must match the student profile. Null targets act as wildcards, so a post with all targets null is for all students.
- `FeedService` requires an enabled student account with a complete audience profile before asking the repository for eligible posts.
- The feed service is not yet exposed over HTTP. It must receive the ID of the authenticated student, not an arbitrary ID supplied by a browser.

### Authentication and student profile API

- Public registration creates a **STUDENT** role only. The client cannot select its own staff/admin role.
- Login verifies a password hash and returns a 30-minute JWT bearer token.
- Student profile endpoints use the account ID from the signed token. Profile updates cannot change the account role or registration number.
- Spring Security requires `ROLE_STUDENT` for `/api/students/**`; the metadata API and registration/login routes remain public.
- Passwords use Spring Security's delegating password encoder, which stores bcrypt hashes by default. A random 32-byte signing key is generated into the ignored `.env` file.

### Phone-first layout

- The stylesheet now starts with a one-column, narrow-screen layout. Wider catalogue columns only appear at larger breakpoints.
- The top navigation wraps to a second row on small screens so labels do not crowd the brand.
- Main text is readable at phone width, content can wrap without horizontal scrolling, and buttons/navigation have larger tap areas (about 44px minimum for buttons).
- The viewport meta tag is already set for mobile scaling in `frontend/src/index.html`.
- The page shows two illustrative audience examples: a restricted hostel briefing and a college-wide notice with “Audience: All students.” These are examples, not published posts.

## 4. What changed in this update

- Added the explicit all-student case to the product direction and this documentation. The database represents it as no audience restrictions.
- Reworked the student-facing page to use a mobile-first layout and added an all-student notice example.
- Added the V2 account/profile and post/audience schema, JPA mappings, repository matcher, and feed service.
- Added public student registration/login, signed access tokens, authenticated account lookup, and student profile read/update endpoints with role checks.
- Updated the project direction notes and this living progress log as the backend phases advance.
- Created this `documentation/PROJECT_PROGRESS.md` file as the living project log. No Word report was created for this update.

## 5. Status at a glance

| Area | Status | Notes |
| --- | --- | --- |
| V1 reference data and metadata API | Implemented | MySQL/Flyway foundation and read-only endpoints exist. |
| Basic presentation frontend | Implemented | Angular app fetches backend catalogue data. |
| Phone-first noticeboard layout | Implemented | Single-column by default; desktop columns at wider widths. |
| V2 accounts/profile/posts schema | Implemented | Migration applied to local MySQL; Hibernate validates mappings at startup. |
| Exact feed matching | Started | Repository query/service exist; no authenticated HTTP feed endpoint yet. |
| Student registration/login/profile APIs | Implemented | JWT bearer authentication and student-only route access; staff account administration remains. |
| Staff authoring and publishing | Not implemented | Needs role/scope validation and review before publish. |
| Neural audience suggestions | Not implemented | Requires dataset, training/evaluation, inference service, and staff review UI. |
| Student feed screen and staff workflow | Not implemented | Frontend is still a foundation/demo page. |
| Automated tests | Not run | Build/compile checks are not a substitute for tests. |

## 6. Technical tools and structure

- **Backend:** Java 21, Spring Boot 4.2, Spring Data JPA, Bean Validation, Flyway.
- **Database:** MySQL 8.4, run locally with Docker Compose.
- **Frontend:** Angular 22, TypeScript, Angular `HttpClient` and signals.
- **Planned ML:** Python and scikit-learn; TF-IDF features plus `MLPClassifier` for neural text classification.
- **Build tools:** Maven wrapper for the backend; npm for the frontend.

Useful source locations:

- `backend/src/main/resources/db/migration/` — database migrations.
- `backend/src/main/java/com/campusfeed/api/domain/` — JPA entities and enums.
- `backend/src/main/java/com/campusfeed/api/repository/PostRepository.java` — strict audience eligibility query.
- `backend/src/main/java/com/campusfeed/api/feed/FeedService.java` — validates student profile availability before feed lookup.
- `frontend/src/app/app.html` and `frontend/src/app/app.css` — noticeboard and responsive layout.
- `docs/PROJECT_DIRECTION.md` — audience, AI, and phase decisions.
- `docs/SRS.md` — original requirements baseline; where requirements differ, the project direction addendum currently takes precedence pending mentor review.

## 7. What remains

1. Apply and verify Flyway V2 against the local MySQL database.
2. Add the frontend login and student profile screens; connect them to the implemented APIs.
3. Add staff account setup/admin, post creation/editing, and validate that staff may publish only within their allowed scope.
4. Expose the existing feed matching service through an authenticated student feed endpoint; support pagination and post type filters as needed.
5. Build the phone-sized student feed and staff publishing/review screens.
6. Create and label a balanced audience dataset, including hard-negative examples and varied ways to write levels (for example “Level 4”, “Level Four”, “L4”).
7. Train/evaluate the MLP classifier, report class-level metrics, and add the audience suggestion endpoint with a safe unavailable/low-confidence fallback.
8. Connect AI suggestions to staff review; store accepted suggestions and edits so evaluation/override rates can be reported.
9. Add automated checks for audience matching, all-student notices, role access, model evaluation, and the main user workflows.
10. Prepare repeatable demo data, setup instructions, limitations, and a mentor presentation.

## 8. Working timeline to 11 January 2027

These are estimates; adjust them after mentor feedback and actual model/data results.

| Dates | Work | Demonstration goal |
| --- | --- | --- |
| 8–11 Dec | Review foundation, confirm audience fields, add the profile/post data layer, and revise the page for phones. | Explain exact targeting, all-student notices, and intended neural-AI role. |
| 12–18 Dec | Apply V2 to MySQL, connect frontend login/profile screens, and refine role handling. | Log in as a student and show their saved audience profile. |
| 19–25 Dec | Scoped staff post creation/editing and publishing; authenticated feed endpoint. | Publish a targeted notice; compare matching and non-matching student feeds. |
| 26 Dec–1 Jan | Finish expiry/archive rules and build phone-first student feed and staff workflow. | Demonstrate end-to-end notice delivery, including an all-student notice. |
| 2–6 Jan | Prepare labels, normalize level phrases, train and evaluate the MLP. | Show audience suggestions, confidence, and held-out evaluation metrics. |
| 7–9 Jan | Integrate staff suggestion review and correction tracking. | Accept/edit a suggestion, publish, and view eligible results. |
| 10–11 Jan | Fix issues, prepare final demo data and presentation, summarize limitations. | Present the full staff-to-student flow and project evaluation. |

## 9. Current verification and mentor checkpoint

- Angular production build succeeded after the mobile-first redesign. A 375px-wide phone preview showed both notice examples without horizontal page overflow.
- Backend Maven compile and Spring Boot startup succeeded after the V2, security, authentication, and profile API additions. V2 applied to local MySQL and Hibernate validated the schema.
- `git diff --check` reported no whitespace errors.
- No automated tests were run. The local database migration and application startup were checked, but endpoint behavior still needs automated coverage.
- The local browser preview showed the new layout, but the catalogue displayed the API error state while the backend was stopped.

For the next mentor discussion, ask them to confirm: (1) the all-student/no-restriction behavior, (2) whether residence is student-declared or staff-verified for the demo, (3) whether a post can target a specific level or a whole VETA/Diploma/Degree category, and (4) whether TF-IDF + MLPClassifier satisfies the intelligence-systems requirement.

## 10. Learning focus for the next coding step

Study these concepts while reviewing the authentication and profile APIs:

- SQL foreign keys, unique constraints, and `CHECK` constraints.
- JPA `@ManyToOne` relationships and enum persistence.
- Authentication versus authorization: how the backend identifies a student and then checks their role.
- Why the server must use the authenticated student's profile instead of accepting a student ID from the client.

See the phase-one video links and mentor checkpoints in `docs/PROJECT_DIRECTION.md`. We will add focused learning links for the next phase as we begin it.
