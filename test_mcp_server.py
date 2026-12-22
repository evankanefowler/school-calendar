"""Tests for the add_event tool. Runs against school_calendar_test, never the real database."""

import os

# mcp_server reads DATABASE_URL at import time, so this must be set before importing it.
# Assigned (not setdefault) so a DATABASE_URL in the shell can't point tests at real data.
TEST_DB_URL = "dbname=school_calendar_test"
os.environ["DATABASE_URL"] = TEST_DB_URL

import psycopg  # noqa: E402
import pytest  # noqa: E402
from mcp.server.mcpserver.exceptions import ToolError  # noqa: E402

import mcp_server  # noqa: E402
from mcp_server import add_event  # noqa: E402


@pytest.fixture(autouse=True)
def clean_events():
    assert mcp_server.DATABASE_URL == TEST_DB_URL, "Refusing to run: not the test database"
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("TRUNCATE school_events RESTART IDENTITY")


def count_rows(source_email_id=None, title=None, event_date=None):
    """Count matching rows; with no arguments, count every row."""
    with psycopg.connect(TEST_DB_URL) as conn, conn.cursor() as cur:
        if source_email_id is None:
            cur.execute("SELECT count(*) FROM school_events")
        else:
            cur.execute(
                "SELECT count(*) FROM school_events "
                "WHERE source_email_id = %s AND title = %s AND event_date = %s",
                (source_email_id, title, event_date),
            )
        return cur.fetchone()[0]


def test_valid_event_is_added():
    # Arrange
    args = {"title": "Pizza lunch", "event_date": "2027-01-14", "source_email_id": "email-001"}

    # Act
    result = add_event(**args)

    # Assert
    assert result["status"] == "added"
    assert isinstance(result["id"], int)
    assert result["event"]["event_date"] == "2027-01-14"
    assert count_rows("email-001", "Pizza lunch", "2027-01-14") == 1


def test_duplicate_returns_already_exists():
    # Arrange
    args = {"title": "Pizza lunch", "event_date": "2027-01-14", "source_email_id": "email-001"}
    add_event(**args)

    # Act
    result = add_event(**args)

    # Assert
    assert result["status"] == "already_exists"
    assert count_rows("email-001", "Pizza lunch", "2027-01-14") == 1


def test_non_iso_date_is_rejected():
    # Arrange
    args = {"title": "Pizza lunch", "event_date": "Jan 14", "source_email_id": "email-001"}

    # Act
    with pytest.raises(ToolError, match="YYYY-MM-DD"):
        add_event(**args)

    # Assert
    assert count_rows() == 0


def test_unknown_email_id_is_rejected():
    # Arrange
    args = {"title": "Pizza lunch", "event_date": "2027-01-14", "source_email_id": "email-999"}

    # Act
    with pytest.raises(ToolError, match="No email with id"):
        add_event(**args)

    # Assert
    assert count_rows() == 0


def test_blank_title_is_rejected():
    # Arrange
    args = {"title": "   ", "event_date": "2027-01-14", "source_email_id": "email-001"}

    # Act
    with pytest.raises(ToolError, match="title must not be empty"):
        add_event(**args)

    # Assert
    assert count_rows() == 0
