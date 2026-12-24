"""Tests for desktop input bounds and browser URL policy."""
import pytest
from mika.desktop.models import ScreenPoint, ScreenFrame, UIElement
from mika.browser.policy import BrowserPolicy

def test_screen_point_rejects_out_of_bounds():
    with pytest.raises(ValueError):
        ScreenPoint(800, 600).validate(800, 600)

def test_screen_frame_and_ui_element_validate():
    assert ScreenFrame(10, 10, "now", b"image").width == 10
    with pytest.raises(ValueError):
        UIElement("", "button", (0, 0, 10, 10))

def test_browser_policy_accepts_allowlisted_https_host():
    policy = BrowserPolicy({"example.com"})
    assert policy.validate_url("https://example.com/help") == "https://example.com/help"

@pytest.mark.parametrize("url", [
    "file:///C:/Windows/win.ini",
    "javascript:alert(1)",
    "http://localhost/admin",
    "http://127.0.0.1/",
    "https://not-allowed.example/",
    "https://user:pass@example.com/",
])
def test_browser_policy_blocks_unsafe_or_unapproved_urls(url):
    with pytest.raises(ValueError):
        BrowserPolicy({"example.com"}).validate_url(url)
