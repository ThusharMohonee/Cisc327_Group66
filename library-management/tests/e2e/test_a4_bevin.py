"""Assignment 4 E2E tests - Member B (Bevin).

Workflows covered (Member A covers the Books page):
  1. Success: add a book and a member, check the book out, then return it,
     verifying the loan row and the book's available copies at each step.
  2. Error: check out a book ID that does not exist; no loan is created.

Every test creates its own data with unique names, so the tests do not
depend on each other or on anything already in the in-memory store.
Run with the app (or the Docker container) listening on port 5000:
    python -m pytest tests/e2e -v --headed
"""
import os
import uuid
from datetime import date, timedelta

from playwright.sync_api import Page, expect

BASE_URL = os.environ.get("E2E_BASE_URL", "http://127.0.0.1:5000")
LOAN_PERIOD_DAYS = 14


def add_book(page: Page, title: str, copies: int) -> str:
    """Add a book through the Books page and return its ID as shown in the table."""
    page.goto(f"{BASE_URL}/ui/books")
    page.locator('input[name="title"]').fill(title)
    page.locator('input[name="author"]').fill("E2E Author")
    page.locator('input[name="isbn"]').fill("978-0000000000")
    page.locator('input[name="total_copies"]').fill(str(copies))
    page.get_by_role("button", name="Add Book").click()
    row = page.locator("tr", has_text=title)
    expect(row).to_be_visible()
    return row.locator("td").nth(0).inner_text().strip()


def add_member(page: Page, name: str, email: str) -> str:
    """Add a member through the Members page and return their ID as shown in the table."""
    page.goto(f"{BASE_URL}/ui/members")
    page.locator('input[name="name"]').fill(name)
    page.locator('input[name="email"]').fill(email)
    page.get_by_role("button", name="Add Member").click()
    row = page.locator("tr", has_text=email)
    expect(row).to_be_visible()
    expect(row).to_contain_text(name)
    return row.locator("td").nth(0).inner_text().strip()


def loan_row(page: Page, book_id: str, member_id: str):
    """The Loans table row for this book and member (columns: ID, Book ID, Member ID, ...)."""
    return page.locator(
        f"xpath=//table//tr[td[2][normalize-space()='{book_id}'] "
        f"and td[3][normalize-space()='{member_id}']]"
    )


def available_copies(page: Page, title: str):
    """The Available cell of a book's row on the Books page."""
    page.goto(f"{BASE_URL}/ui/books")
    return page.locator("tr", has_text=title).locator("td").nth(5)


def test_checkout_and_return_book_workflow(page: Page):
    """Success: a member checks out a book and returns it; the loan and copy counts update."""
    uid = uuid.uuid4().hex[:6]
    title = f"E2E Loan Book {uid}"
    book_id = add_book(page, title, copies=2)
    member_id = add_member(page, f"Loan Member {uid}", f"loan.{uid}@example.com")
    expect(available_copies(page, title)).to_have_text("2")

    # Check the book out on the Loans page
    page.goto(f"{BASE_URL}/ui/loans")
    expect(page.get_by_role("heading", name="Loans")).to_be_visible()
    page.locator('input[name="book_id"]').fill(book_id)
    page.locator('input[name="member_id"]').fill(member_id)
    page.get_by_role("button", name="Check Out").click()

    # The new loan appears: not yet returned, due one loan period after it was made
    row = loan_row(page, book_id, member_id)
    expect(row).to_have_count(1)
    cells = row.locator("td")
    loan_date = date.fromisoformat(cells.nth(3).inner_text().strip())
    expect(cells.nth(4)).to_have_text((loan_date + timedelta(days=LOAN_PERIOD_DAYS)).isoformat())
    expect(cells.nth(5)).to_have_text("-")
    expect(row.get_by_role("button", name="Return")).to_be_visible()

    # One copy is now out
    expect(available_copies(page, title)).to_have_text("1")

    # Return the book
    page.goto(f"{BASE_URL}/ui/loans")
    loan_row(page, book_id, member_id).get_by_role("button", name="Return").click()

    # The loan shows a return date and can no longer be returned
    row = loan_row(page, book_id, member_id)
    expect(row.locator("td").nth(5)).to_have_text(loan_date.isoformat())
    expect(row.get_by_role("button", name="Return")).to_have_count(0)

    # Both copies are available again
    expect(available_copies(page, title)).to_have_text("2")


def test_checkout_nonexistent_book_creates_no_loan(page: Page):
    """Error: checking out a book ID that does not exist creates no loan."""
    uid = uuid.uuid4().hex[:6]
    member_id = add_member(page, f"No Book Member {uid}", f"nobook.{uid}@example.com")
    missing_book_id = "999999"

    page.goto(f"{BASE_URL}/ui/loans")
    rows_before = page.locator("table tr").count()

    page.locator('input[name="book_id"]').fill(missing_book_id)
    page.locator('input[name="member_id"]').fill(member_id)
    page.get_by_role("button", name="Check Out").click()

    # The app stays on the Loans page and the table has no new row
    expect(page).to_have_url(f"{BASE_URL}/ui/loans")
    expect(page.locator("table tr")).to_have_count(rows_before)
    expect(loan_row(page, missing_book_id, member_id)).to_have_count(0)
