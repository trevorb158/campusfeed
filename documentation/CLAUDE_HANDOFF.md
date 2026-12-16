# CampusFeed handoff: review notes from the 15 December 2026 improvement session

**Written for:** the next coding assistant (Codex / ChatGPT) and the project owner.
**Branch:** `codex/phase-2-auth-profile`, HEAD `653adbc`. **Nothing is committed or pushed.** All work below is uncommitted in the working tree for review.
**Rule followed:** no visual redesign, no new dependencies, no database migration, no change to existing data.

## 1. What I understood about CampusFeed

AI-assisted notice board for Arusha Technical College. Staff (SUPER_ADMIN, DEPT_ADMIN, UNIT_ADMIN) write news/adverts, an in-house neural network suggests the audience, staff review and publish, and the **Spring Boot backend alone decides delivery**: a student sees a notice only if it is PUBLISHED, not expired/archived, the author is enabled, and every non-null target field (department, level *or* study category, gender, residence, funding) matches the student profile. Null target = unrestricted; all null = all students.

Stack: Spring Boot 4.2 / Java 21 / JPA / Flyway V1-V5 / MySQL 8.4 (Docker, host port 3307); Angular 22 standalone components with signals (`frontend/src/app/*`); `ml-service/` is a **dependency-free pure-Python** MLP (hand-written backprop, `http.server`, port 8090), *not* FastAPI/scikit-learn as `.github/copilot-instructions.md` still says. Two models: `model.json` (department, study group, residence heads) and `loan-model.json` (funding). Gender is deliberately manual (no neural head).

## 2. What I inspected

All backend Java and SQL migrations, both Python trainers, `model.py`, `server.py`, every Angular file and stylesheet, seed scripts, README, ml-service README, `docs/PROJECT_DIRECTION.md`, `documentation/PROJECT_PROGRESS.md`, UI design direction. I ran the stack against a **scratch copy** of your database (see section 9) and tested the API, the feed filter, error responses and the neural model with realistic notices.

## 3. Problems found (all reproduced, not guesses)

| # | Problem | Evidence |
|---|---|---|
| 1 | **Feed pagination duplicated and skipped notices.** The feed query ordered by `published_at` only. The column has one-second precision and the demo data has 31 published notices with only 19 distinct timestamps. With ties, MySQL returns rows in different orders for different pages. | With 40 extra same-second notices in the scratch DB, 7 of 8 students got duplicates and missing notices (one student never saw notices 54 and 55). Independent oracle script compared API output to raw DB rows. Current real data was fine only because no student has more than 17 eligible notices (page size 20). |
| 2 | **Every validation failure showed "Invalid request content."** Angular adds `novalidate` to forms, so blank or short fields reach the API and students/staff were told nothing useful. Bad JSON/enum/date gave "Failed to read request". | Probed register, login, profile, notice and suggestion endpoints. |
| 3 | **Expired or invalid token left the app stuck.** The 30-minute JWT has no refresh. A 401 on save/photo/etc. only produced "Could not save...", with no way out except signing out. Also the frontend sent the stale token to public routes (login, register, meta), and Spring rejects an invalid bearer token even on `permitAll` routes, so after an expiry plus page reload the department/level lists could fail to load. | Read `auth.interceptor.ts`, `app.ts`; confirmed Spring answers 401 with an empty body for an invalid token. Not reproduced in a browser (see section 7). |
| 4 | **Disabled student with a live token got HTTP 500 on the feed** (`IllegalArgumentException` / `IllegalStateException` in `FeedService` were never mapped). | Code reading; the profile endpoints already returned 401 for the same case. |
| 5 | **Stale / contradictory UI text.** Registration said funding is "optional" although it is required. The directory page said the AI model is "planned" although it is live. Staff notice list showed raw enum text (`MALE · HOSTEL`, `DIPLOMA`). The publish confirmation did not restate the audience. | Read the templates. |
| 6 | **Neural model invented audience fields.** See section 5. | Reproduced with 32 hand-written realistic notices. |

## 4. What I changed and why

### Backend
- `repository/PostRepository.java`: feed query now `order by p.publishedAt desc, p.id desc` (deterministic paging). Fixes problem 1. **Eligibility rules are unchanged.**
- `feed/FeedService.java`: missing/disabled student now returns **401** (`ResponseStatusException`), incomplete profile returns **409** with a plain message, instead of 500. The frontend already signs out on 401/403.
- `config/ApiExceptionHandler.java` (new): extends `ResponseEntityExceptionHandler`, keeps the default RFC 7807 bodies, but validation errors now say e.g. `Password must be 8 to 72 characters.` / `Full name is required.` / `Enter a valid email address.` and unreadable bodies say `The request could not be read. Check the selected options and dates.` Only the first failing field is reported. Field order is the validator's, not form order.
- `src/test/.../feed/FeedPaginationTests.java` (new): `@SpringBootTest @Transactional` (rolls back, leaves no rows). Publishes 45 notices in the same second and asserts paging returns no duplicates and misses none.

### Frontend (text and behaviour only; CSS and layout untouched)
- `auth.interceptor.ts` + new `session-expiry.ts` + `app.ts`: do not attach the token to `auth/login`, `auth/register`, `meta/`; when an authenticated call returns 401, the app signs out and shows **"Your session has expired. Please sign in again."**
- `app.html`: removed "Funding status is optional", replaced "The planned model will suggest..." with present-tense wording.
- `staff-workspace.ts/.html`: notice audience line now uses readable labels (Male, College hostel, Diploma...). The publish confirmation names the audience and warns clearly when it is **ALL students**.

### Neural network (see section 5)
New `ml-service/background.py`, `evaluate.py`, `eval_notices.json`; `train.py` and `train_loan.py` use the new corpus; `model.json` and `loan-model.json` retrained.

## 5. Neural network changes

Problem: the old synthetic data always placed the audience phrase in three fixed templates, so ordinary words ("in", "students", "campus") became evidence. The model invented residence and funding targets and treated incidental mentions ("Level 4 is a prerequisite", "the ICT lab") as targeting.

Change (architecture, `model.py`, `server.py`, API contract and thresholds are **unchanged**; the network is still the decision maker, no rules were added):
- New `ml-service/background.py`: neutral notices, incidental mentions, notices naming two departments or two levels (labelled "no single target", since one field cannot express them), and real targets written inside varied sentences.
- `train.py` / `train_loan.py` import it and add about 4,700 / 2,550 extra examples, same fixed seeds, weights rounded to 5 decimals. `model.json` and `loan-model.json` retrained (about 2.5 min and 1.5 min).
- New `ml-service/eval_notices.json` (32 hand-written realistic notices, **not** from the training templates, written before retraining and frozen) and `ml-service/evaluate.py`. New unit test in `test_model.py` guards the invention bug.

Result on the frozen 32-notice set (baseline = original `HEAD` models):

| Field | Targets | False suggestions before to after | Precision before to after | Recall before to after |
|---|---|---|---|---|
| department | 7 | 3 to 1 | 0.70 to 0.88 | 1.00 to 1.00 |
| study group | 11 | 1 to 0 | 0.92 to 1.00 | 1.00 to 1.00 |
| residence | 4 | 9 to 0 | 0.31 to 1.00 | 1.00 to 0.75 |
| funding | 3 | 3 to 0 | 0.50 to 1.00 | 1.00 to 1.00 |

Total wrong suggestions: **16 to 1**. Remaining misses (`python3 ml-service/evaluate.py -v`): "day scholars" notice gets no residence suggestion (confidence 0.56, staff choose manually), and "Bus passes ... student affairs office" still suggests BUS from the word "bus" (0.98). The model now prefers to abstain over guessing. The synthetic held-out accuracy in `model.json` is still 1.0 and still meaningless for real text.

## 6. Database migrations

**None.** Flyway stays at V5. No schema or data change.

**Files modified:** `backend/.../repository/PostRepository.java`, `backend/.../feed/FeedService.java`, `frontend/src/app/{app.ts,app.html,auth.interceptor.ts,staff-workspace.ts,staff-workspace.html}`, `ml-service/{train.py,train_loan.py,test_model.py,model.json,loan-model.json,README.md}`, `documentation/PROJECT_PROGRESS.md`.
**Files created:** `backend/.../config/ApiExceptionHandler.java`, `backend/src/test/.../feed/FeedPaginationTests.java`, `frontend/src/app/session-expiry.ts`, `ml-service/{background.py,evaluate.py,eval_notices.json}`, `documentation/CLAUDE_HANDOFF.md`.
**Pre-existing local changes left alone:** `frontend/angular.json` (analytics id), `docs/CampusFeed_Progress_Report_2026-12-08.docx`, 13 images in `frontend/public/`.

## 7. Tests and builds run (all against scratch DB / ports 8081-8082, never the real DB)

| Check | Result |
|---|---|
| Backend baseline, before changes: `./mvnw test` (needs online Maven for Surefire) | `contextLoads` passed (Flyway validated 5 migrations, Hibernate mappings valid) |
| Backend after changes: `./mvnw test` | **2 tests, 0 failures**: `ApiApplicationTests`, new `FeedPaginationTests` |
| Feed oracle (independent recomputation from raw DB rows vs. API, all 8 real students) | Before fix with 40 same-second notices: **7 of 8 students mismatched** (duplicates and missing). After fix: **all 8 match, 0 duplicates, 0 missing**. On the real data alone it also matched before the fix |
| Error-message probes (register, login, profile, notice, suggestion, bad JSON/enum/date) | Messages now name the field; 401/403/404/405 behaviour unchanged |
| `python3 -m unittest discover -s ml-service -p 'test_*.py'` | Baseline 5 OK. After: **6 OK** (new anti-invention test fails on the original model) |
| `python3 ml-service/evaluate.py` | See section 5 |
| `ng build` (production) | Baseline OK 371.77 kB. After OK 372.73 kB, no warnings |
| Local files | `frontend/angular.json` and all untracked photos/docx re-checked by SHA-256 against the starting snapshot: **identical** |
| Not run | Browser/UI click-through, `npm test` (no test target exists), load or security testing |

Failures encountered: `./mvnw -o test` (offline) failed because Surefire plugin jars had never been downloaded, which shows the backend tests had never run in this environment. Online run succeeded. No test failed.

## 8. Unfinished / not done

- **Gender is still manual.** `PROJECT_DIRECTION.md` says the AI may suggest gender, but the previous session chose manual and I did not reverse that. A 5th head would follow the same pattern (needs `HEADS`, trainers, `SuggestionService` records, `suggestions` UI).
- **No token refresh.** Expiry now fails clearly, but staff who compose a long notice for more than 30 minutes lose the unsaved form on re-login. A sliding refresh endpoint is the proper fix.
- **Frontend has no automated tests** (`angular.json` has no `test` target, `npm test` fails; pre-existing). UI changes are verified by `ng build` only.
- The Playwright/browser download was cancelled for time, so **no browser run of the UI changes** (session-expiry flow, new confirmation text). Please click through them once.
- Multi-department / multi-level audiences cannot be expressed (single-valued fields); the model now abstains on them rather than guess.
- Still open from before: hard-coded `http://localhost:8080/api` in four frontend files; demo email aliases hard-coded in `AuthService`; no login rate limiting; funding and residence are self-declared; photos use `LONGBLOB` in MySQL; unit-admin scope is college-wide.

## 9. Risks, limitations, decisions needing review

1. **Model quality numbers are indicative only.** The evaluation set (32 notices) was written by the assistant, is small, and I looked at failures from the same style of text while designing the new training data. Do not read the numbers as real-world accuracy. Staff review stays mandatory. Replace with real, consented campus notices when available.
2. **Retrained weights change suggestions.** `model.json` / `loan-model.json` are binary-like JSON diffs. Review `evaluate.py -v` output rather than the diff. Revert with `git checkout -- ml-service/model.json ml-service/loan-model.json` if you disagree (`train*.py` would then not reproduce them).
3. `ApiExceptionHandler` replaces Spring Boot's auto-configured problem-details handler for validation and unreadable-body errors only; other exceptions fall through to the same defaults. Please confirm the response shape (`{detail,status,title}`) is still what the frontend reads: it is (`messageFrom` reads `error.error.detail`).
4. Backend tests need the MySQL environment variables and run Flyway on whatever database they point at. **Point them at a scratch database**, not your real one (the new test rolls back; `contextLoads` runs migrations).
5. Your running services (Spring on 8080, Python on 8090, `ng serve` on 4201) were **not restarted**. They still run the old backend and old model. `ng serve` has already hot-reloaded the new frontend, which is compatible with the old backend.

## 10. Exact instructions to continue

```bash
cd /home/trevor/Projects/campusfeed
git status                       # my changes are uncommitted; angular.json + untracked photos/docx are yours and untouched
git diff --stat                  # review
# scratch DB so tests never touch your data
docker run -d --rm --name cf-scratch -e MYSQL_ROOT_PASSWORD=scratchpw -e MYSQL_DATABASE=campusfeed_scratch -p 127.0.0.1:3399:3306 mysql:8.4
export MYSQL_DATABASE=campusfeed_scratch MYSQL_USER=root MYSQL_PASSWORD=scratchpw DB_HOST=127.0.0.1 DB_PORT=3399 JWT_SECRET=$(openssl rand -base64 32)
(cd backend && ./mvnw test)      # contextLoads + FeedPaginationTests
python3 -m unittest discover -s ml-service -p 'test_*.py'
python3 ml-service/evaluate.py -v
(cd frontend && npx ng build --output-path /tmp/cf-dist)
docker stop cf-scratch
```

To pick up the changes in your running stack: restart `./scripts/run-backend.sh` and `python3 ml-service/server.py` (no migration will run). To retrain: `python3 ml-service/train.py && python3 ml-service/train_loan.py` (about 2-3 minutes).
Do not commit until you are satisfied. Suggested commit split: (1) backend fixes + test, (2) frontend, (3) ml-service retrain + docs.
