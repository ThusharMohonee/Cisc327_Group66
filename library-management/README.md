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

## Tests

```bash
pytest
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
