# CampusFeed presentation checklist

## Start the local system

From the project root, initialize the environment only if it does not already exist, then start MySQL

```bash
test -f .env || ./scripts/init-env.sh
docker compose up -d mysql
```

Use separate terminals from the project root

```bash
./scripts/run-backend.sh
```

```bash
python3 ml-service/server.py
```

```bash
cd frontend
npm install
npm start
```

After the backend has applied migrations, seed the local accounts if needed

```bash
./scripts/seed-demo-accounts.sh
```

Open http://localhost:4200. The frontend forwards API requests through its development server.
For a phone on the same trusted Wi-Fi, start the frontend with
`npm start -- --host 0.0.0.0` and open `http://<computer-LAN-IP>:4200` on the phone.
Use a private network and stop the server afterward. The shared demo password is for local use only.
If access is blocked, check the computer firewall and whether the Wi-Fi isolates devices.

## Check before presenting

From the project root, with services running and the demo accounts seeded

```bash
python3 scripts/smoke-campusfeed.py --local-demo
python3 -m unittest discover -s ml-service -p 'test_*.py'
python3 -m unittest discover -s scripts -p 'test_*.py'
cd frontend && npm run build
```

The smoke check reads data and signs in with local demo accounts. It does not publish notices.
By default it checks the backend on port 8080 directly. To check the frontend proxy too, run

```bash
python3 scripts/smoke-campusfeed.py --api http://localhost:4200/api --local-demo
```

If the proxy returns 404, stop the old frontend server with Ctrl+C and restart it using
`npm start` from `frontend/`. The current start command loads the API proxy.

For backend tests, use a disposable MySQL container. This subshell removes its own container when finished.

```bash
(
  set -e
  name="campusfeed-test-$$"
  docker run -d --rm --name "$name" -e MYSQL_ROOT_PASSWORD=testonly \
    -e MYSQL_DATABASE=campusfeed_test -p 127.0.0.1::3306 mysql:8.4 >/dev/null
  trap 'docker stop "$name" >/dev/null 2>&1 || true' EXIT
  for attempt in $(seq 1 90); do
    if docker exec "$name" mysqladmin ping -h 127.0.0.1 -uroot -ptestonly --silent >/dev/null 2>&1; then break; fi
    sleep 2
  done
  port=$(docker port "$name" 3306/tcp | sed 's/.*://')
  export DB_HOST=127.0.0.1 DB_PORT="$port" MYSQL_DATABASE=campusfeed_test
  export MYSQL_USER=root MYSQL_PASSWORD=testonly JWT_SECRET="$(openssl rand -base64 32)"
  cd backend
  ./mvnw test
)
```

## Walk through the system

1. Sign in as Staff with `super.admin@campusfeed.test` and `password`.
2. Write a notice explicitly for ICT Level 4 students staying in college hostels. Publish using automatic audience selection. If the service requests review, show the draft and select the audience manually.
3. Sign in as Student with `ict.l4.hostel@campusfeed.test` and `password`. Check the targeted notice in the feed.
4. Sign in as `ict.l4.outside@campusfeed.test` with the same password. Check that the hostel notice is absent.
5. Publish an explicit all-student notice as staff and check that both students receive it.
6. Open **AI evaluation** as staff. Explain the difference between exact matches, false suggestions and notices needing review.

Use fresh titles during the walkthrough so you can identify your notices. The backend enforces eligibility from saved profiles. The neural service proposes restrictions and can defer uncertain cases. The current model uses synthetic training data. Real-world accuracy still needs independently reviewed, permissioned notices, as described in [the evaluation guide](REVIEWED_EVALUATION.md).
