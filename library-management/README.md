# Library Management System (LMS)

A small Flask REST API for tracking books, members, and loans. Data is stored
**in memory** (plain Python objects, no database) and is reset every time the
app restarts — this project is meant to run before you've covered databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete books and members, and check
books in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Books | `/ui/books` |
| Members | `/ui/members` |
| Loans | `/ui/loans` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Book**: `id, title, author, isbn, total_copies, available_copies`
- **Member**: `id, name, email, membership_date`
- **Loan**: `id, book_id, member_id, loan_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/books` | List all books |
| POST | `/books` | Create a book |
| GET | `/books/<id>` | Get one book |
| PUT | `/books/<id>` | Update a book |
| DELETE | `/books/<id>` | Delete a book |
| GET | `/members` | List all members |
| POST | `/members` | Create a member |
| GET | `/members/<id>` | Get one member |
| PUT | `/members/<id>` | Update a member |
| DELETE | `/members/<id>` | Delete a member |
| POST | `/loans` | Check out a book (`book_id`, `member_id`) |
| PUT | `/loans/<id>/return` | Return a loaned book |
| GET | `/loans?member_id=&book_id=` | Look up loans |

## End-to-End (E2E) Tests

Browser tests live in `tests/e2e/` and use [Playwright for Python](https://playwright.dev/python/).
They drive the HTML pages under `/ui/...` over HTTP, so the app (or the Docker container) must
already be running on port 5000.

```bash
pip install -r requirements.txt          # includes pytest-playwright
python -m playwright install chromium     # one-time browser download

# Terminal 1: start the app (or the container, see below)
python run.py

# Terminal 2: run the browser tests
python -m pytest tests/e2e -v --headed   # --headed shows the browser
```

Each test creates its own uniquely named books and members, so the tests can run in any
order and more than once against the same server. Set `E2E_BASE_URL` to test a server at
another address (default `http://127.0.0.1:5000`).

The unit tests run without a server: `python -m pytest --ignore=tests/e2e`.

## Docker

**Prerequisites:** Docker Desktop (macOS/Windows) or Docker Engine (Linux).
Check with `docker --version`. Run these commands from the `library-management/` folder.

| Step | Command |
|---|---|
| Build the image | `docker build -t cisc327-a4 .` |
| Run the container | `docker run --rm -p 5000:5000 cisc327-a4` |
| Run it in the background | `docker run -d --rm --name lms -p 5000:5000 cisc327-a4` |
| Stop it | `Ctrl+C` in its terminal, or `docker stop lms` if run with `-d` |
| Pull the published image | `docker pull <dockerhub-user>/cisc327-a4:latest` |

The container listens on **port 5000** (`0.0.0.0` inside the container). With it running,
open `http://127.0.0.1:5000/` in a browser, or run the E2E tests from a second terminal exactly
as above. Stop any local `python run.py` first so port 5000 is free.

**Data is in memory only.** Everything you add is lost when the container stops or restarts;
there is no database or volume.

## Tests

```bash
python -m pytest --ignore=tests/e2e   # unit tests
python -m pytest tests/e2e -v           # E2E tests (app must be running)
```

### Unit & Integration Tests (with Coverage)

```bash
python -m pytest -v --ignore=tests/e2e --cov=app --cov-report=term-missing --cov-fail-under=90
```

### End-to-End (E2E) Playwright Tests

Install Chromium once if not already installed:

```bash
playwright install chromium
```

With the Flask server (or Docker container) running at `http://127.0.0.1:5000`:

```bash
python -m pytest tests/e2e -v
```

## Docker

### Pull & Run from Docker Hub

```bash
docker pull thusharmohonee/cisc327-lms:latest
docker run -d -p 5000:5000 --name lms-container thusharmohonee/cisc327-lms:latest
```

### Build & Run Locally from Source

```bash
docker build -t cisc327-lms:latest .
docker run -d -p 5000:5000 --name lms-container cisc327-lms:latest
```

Once running, access the UI at `http://127.0.0.1:5000` or execute `python -m pytest tests/e2e -v` against the live container.
