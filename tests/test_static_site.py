"""TC-S: static checks on the real HTML/JS files of the FYPilot web app."""
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from fypilot import validators

pytestmark = pytest.mark.static

APP = Path(__file__).resolve().parent.parent / "app"
PAGES = sorted(p.name for p in APP.glob("*.html"))


def soup(name):
    return BeautifulSoup((APP / name).read_text(encoding="utf-8"), "html.parser")


@pytest.mark.parametrize("page_file", PAGES)
def test_page_has_title_viewport_and_lang(page_file):
    s = soup(page_file)
    assert s.title and s.title.string.strip(), "missing <title>"
    assert s.find("meta", attrs={"name": "viewport"}), "not mobile-ready"
    assert s.html.get("lang") == "en", "missing lang attribute (accessibility)"


@pytest.mark.parametrize("page_file", PAGES)
def test_all_local_links_scripts_and_styles_exist(page_file):
    s = soup(page_file)
    refs = [t.get("href") for t in s.find_all(["a", "link"])] + [t.get("src") for t in s.find_all(["script", "img"])]
    local = {r.split("#")[0].split("?")[0] for r in refs
             if r and not r.startswith(("http", "mailto:", "tel:", "#", "javascript:", "data:"))}
    missing = [r for r in local if r and not (APP / r).exists()]
    assert missing == [], f"broken references: {missing}"


@pytest.mark.parametrize("page_file, ids", [
    ("login.html", ["loginForm", "loginEmail", "loginPassword", "loginRole", "loginSubmit", "sessionAlert"]),
    ("dashboard.html", ["fileInput", "uploadBtn", "simBtn", "bellBtn", "notifBadge", "fundForm"]),
    ("supervisor.html", ["gradeTotal", "gradePill", "feedMsg", "feedSend", "auditList"]),
    ("module1.html", ["moduleForm", "m1Title", "m1Amount", "m1Purpose", "reqList"]),
    ("module2.html", ["m2Search", "m2Filter", "m2List", "m2Total"]),
])
def test_elements_required_by_javascript_exist(page_file, ids):
    s = soup(page_file)
    missing = [i for i in ids if not s.find(id=i)]
    assert missing == []


@pytest.mark.parametrize("page_file", PAGES)
def test_images_have_alt_text(page_file):
    assert all(img.has_attr("alt") for img in soup(page_file).find_all("img"))


@pytest.mark.parametrize("page_file", PAGES)
def test_visible_text_has_no_encoding_corruption(page_file):
    """A lone '?' between words (e.g. 'Student ? M. Waqas') is a mojibake defect."""
    text = soup(page_file).get_text(" ")
    assert not re.search(r"\w \? \w", text), re.findall(r".{0,25}\w \? \w.{0,25}", text)[:3]


def test_python_email_rule_is_identical_to_web_app():
    js = (APP / "assets/js/login.js").read_text(encoding="utf-8")
    js_rule = re.search(r"const EMAIL_RE = /(.+?)/;", js).group(1)
    assert js_rule == validators.EMAIL_RE.pattern


def test_python_amount_rule_is_identical_to_web_app():
    js = (APP / "assets/js/module1.js").read_text(encoding="utf-8")
    assert "/" + validators.AMOUNT_RE.pattern + "/" in js


def test_turnstile_secret_key_is_never_shipped_to_the_browser():
    for js in (APP / "assets/js").glob("*.js"):
        assert not re.search(r"0x4AAAAAA\w+_secret|TURNSTILE_SECRET_KEY\s*[:=]\s*['\"]", js.read_text(encoding="utf-8"))
