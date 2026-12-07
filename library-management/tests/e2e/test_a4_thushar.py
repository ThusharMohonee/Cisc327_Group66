import uuid
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:5000"


def test_add_and_delete_book_workflow(page: Page):
    """Happy-path E2E workflow: add a book via /ui/books, verify it in the table, then delete it."""
    unique_id = uuid.uuid4().hex[:6]
    title = f"Clean Architecture {unique_id}"
    author = "Robert C. Martin"
    isbn = f"978-0134494{unique_id[:3]}"

    page.goto(f"{BASE_URL}/ui/books")
    expect(page.get_by_role("heading", name="Books")).to_be_visible()

    # Fill out the Add a Book form and submit
    page.locator('input[name="title"]').fill(title)
    page.locator('input[name="author"]').fill(author)
    page.locator('input[name="isbn"]').fill(isbn)
    page.locator('input[name="total_copies"]').fill("3")
    page.get_by_role("button", name="Add Book").click()

    # Verify the new book row appears with expected title, author, ISBN, and copy counts
    book_row = page.locator("tr", has_text=title)
    expect(book_row).to_be_visible()
    expect(book_row).to_contain_text(author)
    expect(book_row).to_contain_text(isbn)
    expect(book_row).to_contain_text("3")

    # Delete the book and verify it disappears from the table
    book_row.get_by_role("button", name="Delete").click()
    expect(page.locator("tr", has_text=title)).to_have_count(0)


def test_add_book_missing_required_fields_blocked(page: Page):
    """Invalid-input E2E workflow: submitting empty required book fields is blocked without creating a record."""
    page.goto(f"{BASE_URL}/ui/books")
    initial_row_count = page.locator("table tr").count()

    # Leave Title, Author, and ISBN blank and clear Total Copies
    page.locator('input[name="title"]').fill("")
    page.locator('input[name="author"]').fill("")
    page.locator('input[name="isbn"]').fill("")
    page.locator('input[name="total_copies"]').fill("")
    page.get_by_role("button", name="Add Book").click()

    # Verify browser validation prevents submission and no new table row is added
    assert page.url.endswith("/ui/books")
    is_title_invalid = page.locator('input[name="title"]').evaluate(
        "el => !el.checkValidity()"
    )
    assert is_title_invalid is True
    expect(page.locator("table tr")).to_have_count(initial_row_count)