# CampusFeed — Project Progress and Build Notes

## 16 December · ICT account management and evaluation access

- Restricted AI evaluation in the interface and API to ICT Unit accounts with the account-management permission.
- Added ICT account creation and editing for students and staff, including department assignment and enabled status. Existing roles cannot be changed. Protected ICT accounts cannot be edited through this screen.
- Flyway V10 grants the permission to the seeded ICT Unit account. Account edits invalidate existing sessions. Password changes remain in the password-reset workspace.

## 16 December · ICT Unit password resets

- Added a password reset workspace for accounts explicitly granted ICT reset permission. The ICT Unit can search students and staff, verify the selected account and set a new password.
- Backend authorization protects the endpoints. Reset-enabled recovery accounts are excluded, and each reset records the actor, target and time without storing the password in the audit log.
- Password changes advance a credential version, invalidating existing sessions. Flyway V9 enables the seeded ICT Unit account; the local seed also enables it on fresh databases.

## 16 December · Additional staff accounts

- Extended the local seed to cover HODs for all five departments and the Loan Officer, Admission and ICT Unit offices. The office accounts use the existing unit-admin role.
- Clarified that sign-in accepts usernames or admission numbers without email. If an older screen still requests email, restart both frontend and backend after pulling the latest changes.
- Run `./scripts/seed-demo-accounts.sh` after the backend has applied migrations. All local seed accounts use `password`.

## 16 December · Admission numbers and HOD-managed profiles

- Students sign in using admission numbers; staff use usernames. Local examples are `CF-ICT-L4-H`, `ICTHOD`, `Dean` and `registrar`. Email sign-in remains available for existing accounts.
- Removed public registration and student profile updates. Students can view their details. A department admin can create and review students belonging to their own department in **Department students**.
- Flyway V8 adds usernames and a profile review flag. Existing student records remain available for HOD review. Other staff receive a temporary `staff<ID>` username until an administrator assigns one.
- Verified the backend test suite and isolated MySQL/API checks for sign-in, department boundaries and blocked student edits. The browser preview confirmed HOD student creation, admission-number sign-in and a read-only profile.
- Restart the backend to apply V8. Run `./scripts/seed-demo-accounts.sh` after migration to create or complete the local sample accounts. Shared passwords are for local testing only.

## 16 December · Mobile testing

- Checked phone and tablet layouts with a disposable database and a long illustrated announcement. The tested screens had no page-level horizontal overflow.
- Moved the image above long detail text, fixed evaluation selector contrast and enlarged mobile controls. Rechecked the fixes at 320 pixels.
- See [mobile testing notes](MOBILE_TESTING.md) for widths, results and physical-device checks still needed.

## 16 December · Announcement details

- The entire announcement row now opens its detail dialog. Save and Copy remain separate actions.
- The dialog displays the complete text and attached image, with a link to open the full image in a new tab. The close control stays visible while reading long announcements.

## 16 December · Announcement workspace redesign

- Replaced decorative gradients, serif headings and repeated labels with flat surfaces, a locally bundled Noto Sans font and a green action colour. Shared colour, spacing and type tokens live in `frontend/src/styles.scss`.
- Removed the fixed Campus and Portal selectors from sign-in. The authenticated account determines the workspace. The login preview contains clearly labelled sample announcements.
- Added the Recent feed tab for announcements published in the last seven days. The feed uses a single column, compact thumbnails and a detail dialog that opens the full image.
- Simplified the directory and split staff composition and announcement management into separate hash routes. The management table includes title, audience, status, expiry and actions.
- Added an optional issuing-office name to staff accounts with Flyway V7. The feed uses that name, then the staff department, then College administration. The local seed script assigns Registrar to the super-admin demonstration account and College services to the unit-admin demonstration account.
- Verified the production frontend build, isolated automatic publishing, office labels and browser navigation through sign-in, Recent, the detail dialog and staff views. Physical phone access and autofill appearance on every browser still need local checks.

Restart the backend to apply V7, then run `./scripts/seed-demo-accounts.sh` if you want office labels on existing local demo accounts. Restart the frontend with `npm start` from `frontend/`.

## 16 December · Presentation readiness and device access

- Replaced hard-coded browser API addresses with same-origin requests. The Angular development server proxies the API to Spring Boot, allowing a phone on the same trusted network to reach the backend through the frontend host.
- Added a read-only service smoke check and a [presentation checklist](PRESENTATION_CHECKLIST.md) covering startup, targeted notices and all-student notices.
- The production build and an isolated proxy integration check passed, including login, profile and feed access. Physical phone access still depends on the local network and firewall.

## 16 December · Reviewed notice evaluation

- Added a local evaluator for permissioned, de-identified notices with independently reviewed audience labels. It measures the current model and automatic routing without retraining or opening the reserved holdout.
- The evaluator exports aggregate counts and a model fingerprint. An optional staff dashboard selection displays the report when the backend is configured with its path.
- Verified Python tests, the backend test suite, the Angular build and isolated staff API access using synthetic fixtures. No real college notices have been evaluated yet.
- Follow [the review guide](REVIEWED_EVALUATION.md) to prepare a local set and display results. Keep notice text out of Git and review small-sample privacy and accuracy limitations before sharing results.

## 16 December · Fluid dashboard layouts

- Removed fixed maximum widths from the student dashboard, staff workspace and AI evaluation screen. Their grids now use the available viewport width with responsive gutters.
- Student notices use two columns when the feed itself is at least 1,100 pixels wide. Smaller layouts retain one column. The campus context panel moves below the feed on tablets.
- AI evaluation places the comparison and field results side by side on desktops and stacks them on smaller screens.
- Checked 375, 768, 1,050, 1,440, 1,920 and 2,560 pixel widths in a temporary browser session. The dashboard layouts had no page-level horizontal overflow at those widths. The Angular production build passed.

## 16 December · Automatic audience publishing

- New notices default to automatic audience selection. Staff write the notice and select **Publish notice**. The backend saves a draft, asks the neural service to route it and publishes the resolved restrictions.
- The routing service checks model scores and direct audience wording. Conflicts, exclusions, unsupported qualifiers and uncertain results leave the notice in drafts for manual review. Staff can also choose manual audience selection from the start.
- Department admins remain restricted to their own department. The feed continues to enforce the stored audience against student profiles.
- Flyway V6 adds an audience mode. Existing notices remain manual. Restart the backend and neural service after updating.
- Run `python3 ml-service/evaluate_routing.py` to measure automatic decisions on the permitted sets. These examples cannot establish real-world accuracy. The legacy set has no gender labels, and the reserved holdout remains unopened.
- The current checks automatically routed 26 of 101 development notices and 20 of 28 demo notices, with exact audience matches for those routed examples. The remaining notices required review. The legacy set routed 16 of 32, with 15 exact matches and one unscored gender decision. These small, previously inspected sets do not establish production accuracy.

## 16 December · Staff AI evaluation dashboard

- Added a staff-only AI evaluation screen with development, demo and legacy dataset selection. It compares exact matches and notices with false suggestions, and shows precision, recall, wrong, invented and missed suggestions for each audience field.
- Added `GET /api/staff/ai-evaluation`. The API checks the current enabled account and staff role and returns aggregate results only.
- The export script evaluates the current saved models on the three permitted sets, records fingerprints of the model and evaluation inputs, and writes `backend/src/main/resources/ai-evaluation.json`. The reserved holdout stays unopened.
- Regenerate the summary after changing weights, inference code or evaluation examples, then rebuild or restart the backend. The dashboard displays the saved report and does not run training or evaluation on a request.
- Verified staff access for all three staff roles, 401 for unauthenticated access and 403 for students using a temporary database. Checked the screen at phone, tablet and desktop widths.
- Results remain based on small hand-written sets. The development set was used during model development. An independently reviewed, consented set of real college notices is still needed.

Regenerate and test from the project root

```bash
python3 scripts/export-ai-evaluation.py
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 -m unittest discover -s ml-service -p 'test_*.py'
```

## 16 December · Mention-based neural suggestions

- Reviewed Claude's new training harness and completed the full run with 24,000 synthetic notices, 14 epochs and two networks trained in parallel. The resulting version 2 weights are in `ml-service/audience-model.json`.
- The mention network scores department and study-group mentions in context. The sentence network scores residence and funding language. The service can withhold conflicting suggestions and returns short excerpts for staff review. Gender remains a manual choice.
- Connected version 2 to the local prediction endpoint and staff review screen. The backend still validates labels and staff permissions, and the feed uses the approved audience restrictions. No student records are used for training.
- Compared both engines on the development, demo and legacy sets. On 101 development notices, 17 legacy notices had at least one wrong or invented suggestion, compared with 4 for version 2. On 28 demo notices both had zero, although version 2 missed four study-group suggestions. On 32 legacy notices both had one notice with a false suggestion. The reserved holdout was left unopened.
- The development examples were used during model development, so these results do not measure independent real-world accuracy. Some incidental mentions still trigger false suggestions. Staff must review every field before publishing. Collect consented and independently reviewed campus examples for a later evaluation.
- Python unit tests, the Angular production build and backend tests against a temporary MySQL database passed. A temporary neural-service instance returned the expected response shape and rejected an invalid request.

**Updated:** 15 December 2026

**Target presentation/completion date:** 11 January 2027

**Purpose:** A living project record for the student team and mentor. This Markdown file is the current progress document; no new Word report was created for this update.

**UI design direction:** See [`UI_DESIGN_DIRECTION.md`](UI_DESIGN_DIRECTION.md) for the inspiration review, source links, visual rules, anti-vibe-coded checklist, and application plan.

## 15 December · Review pass: feed paging, error messages, session expiry, model quality

- **Fixed feed paging.** The feed ordered by `published_at` (one-second precision) alone, so notices published in the same second could be duplicated or skipped across pages. It now orders by `published_at desc, id desc`. Reproduced with an independent oracle before the fix and re-verified after. Eligibility rules are unchanged. New `FeedPaginationTests`.
- **Clearer errors.** Validation failures now name the field ("Password must be 8 to 72 characters.") instead of "Invalid request content." A disabled student with a live token now gets 401 instead of 500.
- **Session expiry.** An expired or rejected token now returns the user to sign-in with an explanation, and public routes (login, register, metadata) no longer carry a stale token.
- **Wording.** Removed "funding is optional" and "the model is planned", readable audience labels in the staff list, and the publish confirmation now states the audience (with an explicit all-students warning).
- **Neural model retrained** with a shared background corpus (neutral notices, incidental mentions, multi-audience text). On 32 hand-written realistic notices, wrong suggestions fell from 16 to 1 and residence precision from 0.31 to 1.00, with residence recall 1.00 to 0.75 (it abstains more). The set is small and written by the assistant, so the numbers are indicative. See `ml-service/evaluate.py` and `CLAUDE_HANDOFF.md`.
- No migration, no new dependency, no visual change. Not committed. Gender remains a manual choice. The UI changes were checked by production build only.


- Updated registration and profile forms to offer Male and Female for gender, and Private, HESLB loan and Government sponsored for funding. Both fields are required for new registrations and profile saves.
- Staff targeting offers the same values, with unrestricted audience options for notices intended for everyone. The funding neural classifier was retrained for the three new categories.
- Flyway V5 expands the database categories. Existing historical values are preserved without guessing their meaning. Students and staff must choose a current value when editing a record with a previous value.
- The model still uses synthetic notice wording. Funding information is self-declared and is not verified by the system.

## 15 December · Funding audience and visible wording

- Added optional self-declared funding status to registration and student profiles. Staff can target HESLB loan recipients, students with no student loan or students with another loan. Unrestricted notices remain available to all eligible students.
- Added a separate 16-unit neural classifier trained on synthetic funding wording. Staff review suggestions before saving. The model never determines a student's funding status.
- Flyway V4 added the fields, removed the old visible prefix from seeded notice titles and account names, and updated local seed email addresses. The previous email addresses remain usable as sign-in aliases.
- Published four local funding notices. Live checks confirmed that HESLB, no-loan and other-loan accounts received their respective notices. Funding data remains self-declared and requires a privacy and verification review before any real deployment.

## 15 December · Notice photos and demo feed

- Added JPEG/PNG upload for staff drafts, preview and removal. The API validates image format and size, re-encodes uploads as JPEG, and stores them in a separate MySQL table through Flyway V3.
- Student photo requests use the same eligibility rules as the feed. Staff can read photos on their own notices. Photos are served through authenticated endpoints with no-store caching.
- Published 24 clearly labelled local demo notices and adverts using the supplied illustrative photos. Twelve are news and twelve are adverts. The seed script requests AI suggestions and uses matching suggestions after comparison with the reviewed demo targets. Existing published titles are skipped on repeat runs.
- Verified with local demo accounts that the ICT Level 4 hostel student can read the targeted notice photo and the outside-hostel student receives 404.
- Fixed the Spring-to-Python request length so the neural service accepts requests. The supplied photos remain local; confirm rights and replace illustrative images with approved campus assets before public deployment.

## 15 December · Neural audience suggestions

- Added a local Python feed-forward neural classifier with a 24-unit hidden layer and separate outputs for department, study group and residence. Training uses synthetic notice examples and a fixed seed. The trained weights are included in `ml-service/model.json`.
- Added an authenticated staff endpoint that calls the local model, validates labels and enforces department-admin scope. Gender remains a manual choice.
- Added a staff action to analyze the title and content, review model scores and apply suggested fields. Missing suggestions leave existing choices unchanged. Staff still save and publish explicitly, and backend eligibility rules determine delivery.
- The model passed unit checks and the frontend production build and backend compilation passed. Synthetic held-out examples share audience phrases with training, so their high accuracy does not establish real-world performance.
- Start the service with `python3 ml-service/server.py`. See [the model guide](../ml-service/README.md) for training, limitations and next steps. The next checkpoint is evaluation on reviewed campus notices and end-to-end testing with the running database.

## 15 December · Staff publishing

- Added a staff workspace for composing and editing drafts, reviewing audiences, publishing, and archiving notices. Published notices appear in eligible student feeds until expiry or archival.
- Added authenticated staff endpoints under `/api/staff/notices`. The server checks the current account, notice ownership, draft status, and audience scope on each change.
- Department admins must target their assigned department. For this first version, unit admins and super admins can publish across the college. Unit scope needs mentor review because the database does not yet model individual units.
- Staff can choose a specific level or a programme, residence, gender, and expiry. Leaving all audience fields open sends a notice to all students.
- At this checkpoint staff chose the audience manually. The neural suggestion update above adds optional assistance.
- Published two labelled local demo notices through the staff API. Verified that the ICT Level 4 hostel student receives both notices, while the outside-hostel and Business students receive only the all-student notice. Student access to staff routes and a department admin's college-wide draft were denied with HTTP 403.
- The Angular production build, Java compilation, and Spring Boot startup against MySQL succeeded. The optional `scripts/seed-demo-notices.py` script creates the two notices through the local API and leaves existing titles unchanged.

## 15 December · Local demo accounts

- Seeded six student profiles and three staff accounts in the local MySQL database. The student profiles vary department, level, and residence for audience demonstrations.
- Added `scripts/seed-demo-accounts.sh` and its SQL file for repeatable local setup. All seeded accounts use `password`, stored as a bcrypt hash. Existing accounts are preserved on repeat runs.
- Added staff sign-in routing. The publishing workspace and scope enforcement are now implemented in the staff publishing update above.
- Registration now accepts passwords of eight or more characters for the local demo workflow. The shared password is unsuitable for public deployments. See the README for the account list and setup command.

## 15 December · Dark interface and student feed

- Rebuilt the sign-in screen with a responsive split layout, account tabs, and a password visibility control. The screen now uses the supplied campus photograph and the college logo in SVG format.
- Added a three-column desktop dashboard and bottom navigation on phones. The feed supports search, news and advert filters, copying notices, and bookmarks stored in the browser per account.
- Added `GET /api/students/me/feed` with pagination. It uses the signed-in student's ID and the existing eligibility rules. The public sample feed option has been removed.
- The current backend does not support comments, club following, published media or priority fields. Neural suggestions remain to be implemented.
- The Angular production build and Java compilation passed. The sign-in screen and sample feed rendered in the browser. Live database delivery and account interaction checks remain outstanding for this update.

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

The first visible AI task is **audience suggestion**. The local Python classifier reads a notice title and body and suggests structured labels with model scores. It uses normalized word and bigram counts, a tanh hidden layer and separate softmax outputs. Staff confirm or edit suggestions before publishing. Backend rules enforce delivery.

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
- `GET /api/students/me/feed` exposes the feed service using the authenticated student's ID.

### Authentication and student profile API

- Public registration creates a **STUDENT** role only. The client cannot select its own staff/admin role.
- Login verifies a password hash and returns a 30-minute JWT bearer token.
- Student profile endpoints use the account ID from the signed token. Profile updates cannot change the account role or registration number.
- Spring Security requires `ROLE_STUDENT` for `/api/students/**`; the metadata API and registration/login routes remain public.
- Passwords use Spring Security's delegating password encoder, which stores bcrypt hashes by default. A random 32-byte signing key is generated into the ignored `.env` file.
- The Angular app now provides student registration, sign-in, profile viewing/editing, session restore, and sign-out. It adds the bearer token to protected API requests and keeps it in tab-scoped `sessionStorage`.
- Registration loads department and study-level choices from the metadata API. Students can edit their name, department, study level, gender, and declared residence; email and registration number are read-only on the profile screen.
- The account forms and navigation use a phone-first layout with large touch targets and server error messages. Local CORS defaults now include Angular's usual ports 4200 and 4201.
- Implemented the first CampusFeed visual direction using the academic navigation and editorial hierarchy of the Burman University reference, with the burgundy `#6C151E`, green `#0F3D3A`, and cream `#F5DABF` palette. The design notes explain the inspiration and limits in `documentation/UI_DESIGN_DIRECTION.md`.

### Phone-first layout

- The stylesheet starts with a narrow-screen layout, stacks audience guidance and catalogue on tablets, and moves to a paired layout on larger desktop screens. Very wide screens use a wider centered canvas.
- The top navigation wraps into a compact two-row layout on small screens and moves beside the brand when there is room.
- Account registration/profile forms use one column on phones and two columns on wider screens; sign-in remains one column. Text can wrap without forcing horizontal scrolling, and controls retain large tap areas.
- The viewport meta tag is already set for mobile scaling in `frontend/src/index.html`.
- The page shows two explicit audience-rule examples: a restricted ICT/Diploma/Hostel combination and an all-student rule. They explain delivery behavior and are not published notices.

## 4. What changed in this update

- Added the explicit all-student case to the product direction and this documentation. The database represents it as no audience restrictions.
- Reworked the public page into a mobile-first noticeboard foundation and added clear restricted-audience and all-student rule examples.
- Added the V2 account/profile and post/audience schema, JPA mappings, repository matcher, and feed service.
- Added public student registration/login, signed access tokens, authenticated account lookup, and student profile read/update endpoints with role checks.
- Connected those APIs to mobile-friendly student registration, login, and profile screens, including bearer-token handling and session restore.
- Added local CORS support for the alternate Angular development port (4201), and fixed catalogue loading to finish correctly even when a successful API response is empty.
- Reworked the public foundation screen to explain student notice targeting without implying the demonstration examples are real published news.
- Implemented the selected visual direction in the Angular page: green institutional header and footer, editorial green introduction, burgundy audience guidance panel, cream academic catalogue, and warm-white account surfaces.
- Added responsive hierarchy: audience guidance leads on phones; catalogue and guidance sit side by side on wider screens.
- Applied the selected palette and typography, reduced-motion handling, visible focus styles, and the UI inspiration/anti-pattern review document. No third-party template assets or code were added.
- Fixed the CampusFeed brand link so it returns from account screens to the home view.
- Updated the project direction notes and this living progress log as the backend phases advance.
- Created this `documentation/PROJECT_PROGRESS.md` file as the living project log. No Word report was created for this update.

## 5. Status at a glance

| Area | Status | Notes |
| --- | --- | --- |
| V1 reference data and metadata API | Implemented | MySQL/Flyway foundation and read-only endpoints exist. |
| Basic presentation frontend | Implemented | Angular app fetches backend catalogue data. |
| Responsive noticeboard layout | Implemented | Phone, tablet, desktop, and wide-screen breakpoints; account forms adapt to available width. |
| V2 accounts/profile/posts schema | Implemented | Migration applied to local MySQL; Hibernate validates mappings at startup. |
| Exact feed matching | Implemented | Authenticated endpoint and repository rules verified with contrasting demo profiles. |
| Student registration/login/profile APIs | Implemented | JWT bearer authentication and student-only route access; staff account administration remains. |
| Student account frontend | Implemented | Register, sign in, restore tab session, view/edit profile, and sign out. |
| CampusFeed visual direction | Implemented | Dark responsive interface and ATC branding are in place. |
| Staff authoring and publishing | Implemented | Drafts, audience review, publishing, archival, and ownership checks are in place. |
| Neural audience suggestions | Not implemented | Requires dataset, training/evaluation, inference service, and staff review UI. |
| Student feed screen and staff workflow | Implemented | Responsive student feed and staff workspace are connected to the API. |
| Automated tests | Not run | Build/compile checks are not a substitute for tests. |

## 6. Technical tools and structure

- **Backend:** Java 21, Spring Boot 4.2, Spring Data JPA, Bean Validation, Flyway.
- **Database:** MySQL 8.4, run locally with Docker Compose.
- **Frontend:** Angular 22, TypeScript, Angular `HttpClient` and signals.
- **ML:** Python standard library, normalized word and bigram features, and a feed-forward neural classifier trained with backpropagation.
- **Build tools:** Maven wrapper for the backend; npm for the frontend.

Useful source locations:

- `backend/src/main/resources/db/migration/` — database migrations.
- `backend/src/main/java/com/campusfeed/api/domain/` — JPA entities and enums.
- `backend/src/main/java/com/campusfeed/api/repository/PostRepository.java` — strict audience eligibility query.
- `backend/src/main/java/com/campusfeed/api/feed/FeedService.java` — validates student profile availability before feed lookup.
- `frontend/src/app/app.html` and `frontend/src/app/app.css` — noticeboard and responsive layout.
- `documentation/UI_DESIGN_DIRECTION.md` — reference review, design tokens, UI quality checklist, and planned feed/staff integration.
- `docs/PROJECT_DIRECTION.md` — audience, AI, and phase decisions.
- `docs/SRS.md` — original requirements baseline; where requirements differ, the project direction addendum currently takes precedence pending mentor review.

## 7. What remains

1. Create and label a balanced audience dataset, including hard-negative examples and varied ways to write levels such as “Level 4”, “Level Four”, and “L4”.
2. Evaluate the current classifier on real reviewed notices and report class-level metrics. The suggestion endpoint and manual fallback are implemented.
3. Store reviewed suggestions and edits for evaluation. Staff review and apply suggestions in the current workspace.
4. Add automated checks for audience matching, all-student notices, role access, model evaluation, and the main user workflows.
5. Refine unit permissions with mentor feedback and prepare setup instructions, limitations, and the final presentation.

## 8. Working timeline to 11 January 2027

These are estimates; adjust them after mentor feedback and actual model/data results.

| Dates | Work | Demonstration goal |
| --- | --- | --- |
| 8–11 Dec | Review foundation, confirm audience fields, add the profile/post data layer, revise the page for phones, and connect student accounts. | Explain exact targeting, all-student notices, neural-AI role, and show a student profile. |
| 12–18 Dec | Refine role handling and begin staff accounts and scoped post authoring. | Log in as a student and show their saved audience profile. |
| 19–25 Dec | Scoped staff post creation/editing and publishing; authenticated feed endpoint. | Publish a targeted notice; compare matching and non-matching student feeds. |
| 26 Dec–1 Jan | Finish expiry/archive rules and build phone-first student feed and staff workflow. | Demonstrate end-to-end notice delivery, including an all-student notice. |
| 2–6 Jan | Prepare labels, normalize level phrases, train and evaluate the MLP. | Show audience suggestions, confidence, and held-out evaluation metrics. |
| 7–9 Jan | Integrate staff suggestion review and correction tracking. | Accept/edit a suggestion, publish, and view eligible results. |
| 10–11 Jan | Fix issues, prepare final demo data and presentation, summarize limitations. | Present the full staff-to-student flow and project evaluation. |

## 9. Current verification and mentor checkpoint

- Angular production build succeeded after the mobile-first redesign. A 375px-wide phone preview showed both notice examples without horizontal page overflow.
- Backend Maven compile and Spring Boot startup succeeded after the V2, security, authentication, and profile API additions. V2 applied to local MySQL and Hibernate validated the schema.
- Angular production build succeeded with the new student account screens and HTTP interceptor.
- Angular production build succeeded after implementing the selected CampusFeed palette, responsive academic layout, and audience guidance panel.
- Angular production build succeeded after adding responsive phone, tablet, desktop, and wide-screen layout rules.
- `git diff --check` reported no whitespace errors.
- No automated tests were run. The local database migration and application startup were checked, but endpoint behavior still needs automated coverage.
- The configured browser preview server was stopped during the latest visual check, so the redesigned page was not rechecked in a live browser. The production build completed successfully.

For the next mentor discussion, ask them to confirm: (1) the all-student/no-restriction behavior, (2) whether residence is student-declared or staff-verified for the demo, (3) whether a post can target a specific level or a whole VETA/Diploma/Degree category, and (4) whether TF-IDF + MLPClassifier satisfies the intelligence-systems requirement.

## 10. Learning focus for the next coding step

Study these concepts while reviewing the account flow:

- Angular template-driven forms, `[(ngModel)]`, and why each form control needs a unique `name`.
- How an HTTP interceptor adds a bearer token to protected requests.
- What `sessionStorage` does and why the demo signs a student out when the browser tab closes.
- CORS: why the backend must allow the exact local frontend origin and port.
- Authentication versus authorization: how the backend identifies a student and checks their role.

Next, learn text features, training and validation splits, and multilayer perceptrons. Review how the staff service checks permissions and how the feed query applies the approved audience.

See the phase-one video links and mentor checkpoints in `docs/PROJECT_DIRECTION.md`. We will add focused learning links for the next phase as we begin it.
