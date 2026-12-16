# CampusFeed

AI-assisted college news portal. Staff approve AI-suggested audiences; the backend delivers each published post only to students whose profiles match the approved audience.

## Current phase

The Spring Boot API, MySQL database and Angular app support staff publishing and student feeds. A local neural service now suggests audience fields for staff review. See [the project direction and mentor checkpoints](docs/PROJECT_DIRECTION.md) and the original [software requirements specification](docs/SRS.md).

## Run the current foundation

Requirements: Java 21, Node.js 24, npm, Docker Compose.

1. From the project root, initialize local database credentials and start MySQL:

   ```bash
   ./scripts/init-env.sh
   docker compose up -d mysql
   ```

2. In a second terminal, start the API:

   ```bash
   ./scripts/run-backend.sh
   ```

Flyway creates the reference tables and inserts roles, departments, and study levels on startup. It also applies the account/profile and post schema migration. Hibernate checks the schema against the Java entities. The setup script creates an ignored `.env` containing random database passwords and a random JWT signing key; do not commit `.env`.

3. In a third terminal, install the frontend dependencies once and start Angular:

   ```bash
   cd frontend
   npm install
   npm start
   ```

   Open `http://localhost:4200`. The page loads the departments and levels from the live API. The metadata endpoints are `GET /api/meta/departments` and `GET /api/meta/levels`.

   The development server proxies `/api` to the local backend. For a phone on the same trusted network, use `npm start -- --host 0.0.0.0` and open the computer's LAN address on port 4200. For deployment, configure the web server to forward `/api` to Spring Boot.

The backend allows `http://localhost:4200` and `http://127.0.0.1:4200` by default. Set `FRONTEND_ORIGINS` to a comma-separated allowlist when serving the frontend from different origins.

### Student account API

- `POST /api/auth/register` creates a student account only; public registration cannot choose a staff role.
- `POST /api/auth/login` returns a short-lived JWT bearer token.
- `GET /api/auth/me` returns the authenticated account summary.
- `GET /api/students/me/profile` reads the profile belonging to the token's student.
- `PUT /api/students/me/profile` updates that student's profile. The server gets the account ID from the signed token, not from the request body.

Passwords are stored with Spring Security's delegating password encoder (bcrypt by default). Student residence is self-declared in this version and is marked that way in the profile response. Send the login token on protected requests as `Authorization: Bearer <accessToken>`.

If you already had a `.env` file before JWT support was added, add a fresh 32-byte base64 secret before starting the backend:

```bash
printf 'JWT_SECRET=%s\n' "$(openssl rand -base64 32 | tr -d '\n')" >> .env
```

The JWT key must remain private. If it is lost, previously issued tokens stop working and users must log in again.

### Local demo accounts

After starting MySQL and the backend once so Flyway has applied the migrations, run

```bash
./scripts/seed-demo-accounts.sh
```

The script creates nine local demo accounts. Every seeded account uses `password`. Existing accounts with a matching email or registration number are left unchanged. The script connects to the CampusFeed MySQL container and can be run again safely.

| Email | Role or profile |
| --- | --- |
| `ict.l4.hostel@campusfeed.test` | ICT, Level 4, hostel |
| `ict.l4.outside@campusfeed.test` | ICT, Level 4, outside hostel |
| `ict.l5.hostel@campusfeed.test` | ICT, Level 5, hostel |
| `business.l4.hostel@campusfeed.test` | Business, Level 4, hostel |
| `ict.degree@campusfeed.test` | ICT, degree, outside hostel |
| `electrical.veta@campusfeed.test` | Electrical Engineering, VETA, hostel |
| `ict.staff@campusfeed.test` | Department admin, ICT |
| `unit.staff@campusfeed.test` | Unit admin |
| `super.admin@campusfeed.test` | Super admin |

Choose Student or Staff in the portal selector and sign in with the corresponding account. Staff can now save drafts, review their audience, publish, and archive their own notices. Department admins must target their assigned department. Unit admins and super admins can currently publish across the college. The shared password is for local demonstrations only. Do not seed these accounts in a public deployment.

### Run neural audience suggestions

Start the local Python service in a separate terminal before using the staff workspace.

```bash
python3 ml-service/server.py
```

Enter a notice title and content, then select **Suggest audience with AI**. Review and apply the suggested fields before saving. If the service is unavailable, staff can still select the audience manually. See [the model guide](ml-service/README.md) for training, limitations and tests.

### Funding audience

Students select Private, HESLB loan or Government sponsored in their profile, and Male or Female for gender. Staff can target these values or leave each field unrestricted. The AI can suggest a funding type from notice text. The backend applies the saved profile value when filtering notices and photos. Funding is student-declared and has not been verified. Older values remain in existing records until explicitly updated.

### Notice photos and a larger sample feed

Staff can attach one JPEG or PNG (up to 5 MB) to a draft, preview it, replace it or remove it before publishing. Photo access follows the notice's audience rules. The local database migration runs at backend startup.

The local database was populated with 28 sample notices and adverts, including four funding-related notices. To repeat the setup on a fresh local database, start MySQL, the backend, the neural service and seed the demo accounts first. Place the supplied illustrative images under `frontend/public` using the filenames listed in `scripts/seed-rich-demo-notices.py`, then run

```bash
python3 scripts/seed-rich-demo-notices.py
```

The script skips existing published titles. Local sample account addresses no longer include the old prefix. Previous sign-in addresses remain accepted as aliases. It requests AI suggestions and uses only suggestions that match the reviewed demo targets. The photos are local illustrations; verify image permissions before public use.

### Demonstrate audience filtering

With the backend running, optionally publish two labelled demo notices through the local API.

```bash
python3 scripts/seed-demo-notices.py
```

The script leaves existing notices with the same titles unchanged. It publishes one notice for ICT Level 4 hostel students and one for all students. Sign in as `ict.l4.hostel@campusfeed.test`, then as `ict.l4.outside@campusfeed.test` to compare feeds. Both use `password`.

Staff API routes are `GET` and `POST /api/staff/notices`, `PUT /api/staff/notices/{id}`, and `POST /api/staff/notices/{id}/publish` or `/archive`. Students read `GET /api/students/me/feed?page=0`. Staff can manage only their own notices. A draft may be edited before publishing. Archiving removes a notice from student feeds.

## Project structure

See the [presentation checklist](documentation/PRESENTATION_CHECKLIST.md) for startup checks and a walkthrough. See the [reviewed evaluation guide](documentation/REVIEWED_EVALUATION.md) for evaluating approved real notices.

- `backend/`: Spring Boot API, JPA domain classes, and Flyway migrations.
- `frontend/`: Angular application.
- `ml-service/`: local neural text-classification service and training data generator.
- `docs/`: requirements, product-direction addendum, and mentor checkpoints.
- `scripts/`: environment setup and local run helpers.
