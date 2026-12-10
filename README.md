# SPACE

**SPACE** (Study, Planning, Assessment, Comprehension, and Execution) is a study planner web app for students. Final project for CS 420 (Human-Computer Interaction) and CS 333 (Testing and DevOps) at the University of Nevada, Reno.

Author: Pablo Macias (Team 21)

## What works

- **Sign in and create an account (FR1):** Firebase Authentication with email and password, "Keep me signed in", forgot password, show/hide password, and protected pages that send signed-out visitors to the sign-in page.
- **App shell:** Sidebar (Today, Notes, Focus sessions, Settings) and a top bar with the page title, today's date, your email, and Sign out. It matches the Figma design.
- **Today page (FR3-FR5):**
  - Quick add: type something like `Read ch 3 tomorrow 45m` and SPACE picks out the due date (`today`, `tomorrow`, or `YYYY-MM-DD`) and the effort (`45m`, `2h`).
  - Tasks are grouped into Overdue, Due today, Coming up, No due date, and Done, ordered by deadline and then effort.
  - Mark tasks complete or delete them.
- Each user's data is stored separately in Cloud Firestore at `users/{uid}/tasks`.

## Not built yet

- **Notes, Focus sessions, and Settings** show "Coming soon" pages. Their designs are in the Figma file.
- Quizzes (FR8), review scheduling (FR15), folders and tags (FR9), and the PWA setup were cut to fit the timeline.

## Requirements status

| Requirement | Status |
| --- | --- |
| FR1 Sign in and accounts | Done |
| FR3 Tasks (add, complete, delete) | Done |
| FR4 Quick add | Done |
| FR5 Today plan (grouped by deadline, then effort) | Done |
| FR2 Notes | Placeholder page, design in Figma |
| FR6 Focus sessions | Placeholder page, design in Figma |
| FR7 Theme and display settings | Placeholder page, design in Figma |
| FR8 Quizzes | Cut |
| FR9 Folders and tags | Cut |
| FR15 Review scheduling | Cut |

## Technologies

| Part | Technology |
| --- | --- |
| Web app | Python 3.12, Flask, Jinja templates, HTML/CSS/JavaScript |
| Sign-in | Firebase Authentication (checked by the server with the Firebase Admin SDK) |
| Database | Cloud Firestore |
| Tests | pytest, pytest-cov, in-memory fake Firestore, Firebase emulators |
| Code quality | Ruff (lint and format) |
| CI/CD | GitHub Actions, Docker, Google Cloud Run |
| Design | Figma |

## Project structure

```
space/
  __init__.py      App factory: builds the Flask app and registers each part
  config.py        Settings from environment variables (fails fast without SECRET_KEY in production)
  firebase.py      Firestore connection (emulator locally and in CI, real Firestore in production)
  auth.py          Sign-in, sign-out, and the login_required check
  users.py         User profiles, created on first sign-in
  tasks.py         Task rules, quick add parsing, and Firestore reads and writes
  today.py         Groups and orders tasks for the Today page
  task_views.py    Today page routes (quick add, complete, delete)
  pages.py         "Coming soon" pages
  clock.py         Current time and Pacific-time "today" (easy to mock in tests)
  health.py        /health check used by CI and deploys
  templates/       HTML pages
  static/          CSS, sign-in JavaScript, and icons
tests/
  unit/            Fast tests with a fake Firestore and mocked Firebase
  integration/     End-to-end tests against the Firebase emulators
wsgi.py            Entry point for gunicorn
Dockerfile         Container image deployed to Cloud Run
```

## Running locally (Windows PowerShell)

You need Python 3.12, plus Node.js and Java for the Firebase emulators.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
npm install -g firebase-tools
```

Start the emulators in one terminal:

```powershell
firebase emulators:start --project demo-space
```

Run the app in a second terminal:

```powershell
$env:FIRESTORE_EMULATOR_HOST = "127.0.0.1:8080"
$env:FIREBASE_AUTH_EMULATOR_HOST = "127.0.0.1:9099"
$env:GOOGLE_CLOUD_PROJECT = "demo-space"
flask --app space run
```

Then open http://127.0.0.1:5000. Accounts you create locally only exist in the emulator.

## Testing

```powershell
# Unit tests with coverage (CI fails under 75%)
pytest tests/unit --cov --cov-fail-under=75

# Integration tests (starts the emulators, runs the tests, then stops them)
firebase emulators:exec --project demo-space "pytest tests/integration -v"

# Lint and format check
ruff check .
ruff format --check .
```

- **Unit tests:** about 60 tests, around 99% coverage. Firestore is swapped for an in-memory fake, and Firebase Auth and the clock are mocked.
- **Integration tests (7):** sign-in creates a profile; signing in again keeps the profile; a fake token is rejected; sign-out ends the session; a Firestore read/write smoke test; the full task flow (quick add, plan order, complete, delete); and user isolation (one user can't see, complete, or delete another user's task).

## Security

- **Only the server touches the database.** Firestore rules deny all direct access from browsers. The Flask server reads and writes data with its own service account.
- **Every sign-in is checked by the server.** The browser signs in with Firebase, then sends its ID token to `/session`. The server verifies it with the Firebase Admin SDK, and fake or expired tokens are rejected.
- **Users stay separate.** Every task query goes through the signed-in user's own path (`users/{uid}/tasks`). Changing another user's task returns 404, and an integration test checks this.
- **Session cookies:** HttpOnly, SameSite=Lax, and only sent over HTTPS in production. A fresh session is started at every sign-in.
- **Secrets:** production refuses to start without `SECRET_KEY`. Deploy credentials are stored as GitHub secrets, not in the code.
- **Password reset:** shows the same message whether or not an email has an account, so the page doesn't reveal who has signed up.

## Known issues

- On the deployed Today page, part of the page styling isn't applied: the **+ Add** button wraps under the quick add box, and the task cards have no space between them. Everything still works.
- Notes, Focus sessions, and Settings are "Coming soon" pages.

## CI/CD

- **CI** (`.github/workflows/ci.yml`) runs on every pull request and every push to `dev` and `main`. It has four jobs: Ruff lint, unit tests with the 75% coverage gate, integration tests on the emulators, and a Docker build that must start and answer `/health`.
- **Deploy** (`.github/workflows/deploy.yml`) runs on pushes to `main`. It builds the Docker image, deploys it to Google Cloud Run, and checks `/health` on the live service.
- **Branches:** feature branches merge into `dev`, and `dev` merges into `main`.

## AI Usage Statement

I used Claude, an AI assistant made by Anthropic, during the SPACE project in these areas:

- **Design.** Claude helped me turn my Figma "SPACE" prototype into the web interface. It read the Figma file through the Figma connector so the sign-in page and the app shell (sidebar and top bar) match my designs in layout, colors and styling.
- **Debugging.** Claude helped me diagnose problems with the Docker build, the GitHub Actions pipeline, the Cloud Run deployment, and a timezone bug in how "today" was calculated.
- **Documentation.** Claude helped me comment the source code and write this README.
- **Code guidance.** Claude provided guidance and example code, which I used as a reference. I wrote, adapted and integrated the code into my own project, and I wrote most of the tests and ran them myself.

I made all design decisions and scope choices myself, and the requirements came from my own interviews and my earlier project parts (P1–P3). I am responsible for the final submission and can explain how each part works.