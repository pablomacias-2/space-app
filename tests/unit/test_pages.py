"""Unit tests for the app shell and placeholder pages."""

from datetime import date
from unittest.mock import patch

import pytest

PAGES = ["/tasks", "/notes", "/focus", "/settings"]


def _sign_in(client):
    with client.session_transaction() as sess:
        sess["uid"] = "u1"
        sess["email"] = "a@b.com"


@pytest.mark.parametrize("path", PAGES)
def test_pages_redirect_when_signed_out(client, path):
    resp = client.get(path)
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/signin")


@pytest.mark.parametrize("path", PAGES)
def test_pages_render_inside_the_shell(client, path):
    _sign_in(client)
    resp = client.get(path)
    assert resp.status_code == 200
    assert b'class="sidebar"' in resp.data
    assert b"Coming soon" in resp.data


def test_current_page_is_marked_active_in_the_sidebar(client):
    _sign_in(client)
    html = client.get("/notes").get_data(as_text=True)
    assert 'href="/notes" class="nav-link is-active"' in html
    assert 'href="/tasks" class="nav-link"' in html


def test_settings_link_is_active_on_settings_page(client):
    _sign_in(client)
    html = client.get("/settings").get_data(as_text=True)
    assert 'href="/settings" class="sidebar-footer-link is-active"' in html


def test_shell_shows_email_and_sign_out(client):
    _sign_in(client)
    html = client.get("/notes").get_data(as_text=True)
    assert "a@b.com" in html
    assert 'action="/signout"' in html


def test_top_bar_shows_todays_date(client):
    _sign_in(client)
    with patch("space.clock.today", return_value=date(2026, 12, 9)):
        html = client.get("/").get_data(as_text=True)
    assert "Wednesday, December 9" in html
