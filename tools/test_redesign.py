#!/usr/bin/env python3
"""Exercise the rebuilt app through its UI, without a server or external requests.

Build first with ``python3 build.py``, then run ``python3 tools/test_redesign.py``.
Requires Python Playwright and Chromium. SRR_BROWSER_PATH overrides the browser;
SRR_SCREENSHOTS selects the screenshot directory (default: test-results).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

from playwright.sync_api import Page, expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
NAV = ("home", "chapters", "qbank", "study", "more")
KEEP = ("srr-hl", "srr-prog")
TEST_SERVER = "https://srr-tests.invalid"


# Reuse the same computed-foreground/background measurement for study and shell UI.
CONTRAST_REPORT_JS = """elements => {
          elements=elements.filter(element=>element.getClientRects().length && getComputedStyle(element).visibility!=="hidden");
          const rgba = value => (value.match(/[\\d.]+/g)||[]).map(Number);
          const lum = rgb => rgb.slice(0,3).map(n=>n/255).map(n=>n<=.04045?n/12.92:((n+.055)/1.055)**2.4).reduce((a,n,i)=>a+n*[.2126,.7152,.0722][i],0);
          return elements.map(element => {
            let backgrounds=[],node=element;
            while(node && !backgrounds.length){
              const s=getComputedStyle(node),gradient=s.backgroundImage.match(/rgba?\\([^)]+\\)/g);
              if(gradient)backgrounds=gradient.map(rgba).filter(c=>c.length===3||c[3]===1);
              const solid=rgba(s.backgroundColor);
              if(!backgrounds.length && solid.length>=3 && (solid.length===3||solid[3]===1))backgrounds=[solid];
              node=node.parentElement;
            }
            const style=getComputedStyle(element),foreground=rgba(element.tagName.toLowerCase()==='svg'?style.color:(style.webkitTextFillColor||style.color)),l=lum(foreground);
            const ratios=backgrounds.map(c=>{const b=lum(c);return (Math.max(l,b)+.05)/(Math.min(l,b)+.05)});
            return {text:element.textContent.trim()||element.parentElement.textContent.trim().slice(0,90),tag:element.tagName,ratio:Math.min(...ratios),fg:foreground,backgrounds,opacity:style.opacity};
          });
        }"""


def metadata(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = re.search(r'<script\b[^>]*\bid=["\']meta["\'][^>]*>(.*?)</script>', text, re.S)
    if not match:
        raise AssertionError(f"No book metadata in {path}; build the app first")
    return json.loads(match.group(1))


def book_keys(meta: dict) -> list[str]:
    counts: dict[str, int] = {}
    keys = []
    for page in meta["pages"]:
        group = f"ex{page['ch']}" if page.get("ex") else page.get("topic")
        if group:
            counts[group] = counts.get(group, 0) + 1
            keys.append(f"{group}:{counts[group]}")
        else:
            keys.append(page["id"])
    return keys


def fixture(meta: dict) -> tuple[dict, dict, list[str]]:
    """Use existing page keys, including a personal page before a topic.

    This catches confusing a book page number with its shifted reader index.
    The saved note deliberately remains listable even if its text is not in a
    newer edition; navigation must not discard students' saved annotations.
    """
    keys = book_keys(meta)
    topic = next(t for t in meta["topics"] if t.get("p", 0) > 1 and len(t.get("pages", [])) > 1)
    number = topic["p"]
    page_key = keys[number - 1]
    saved_key = keys[number]
    seed = {
        "srr-chz": "1",
        "srr-hmode": "day",
        "srr-page": saved_key,
        "srr-hl": json.dumps({page_key: [{
            "s": 0, "e": 15, "c": "y", "t": "Saved study text",
            "n": "Preserve this study note", "u": 1700000000000,
        }]}),
        "srr-prog": json.dumps({page_key: 2}),
        "srr-upg": json.dumps({"u-regression-before-topic": {
            "a": keys[number - 2], "n": 1700000000000, "s": 1, "c": "b",
        }}),
        "srr-qbset": json.dumps({"mode": "tutor", "pool": "all", "n": 1, "ch": {}}),
    }
    return seed, topic, keys


class MockAccount:
    """A local-only activation service: no request reaches a real account."""

    def __init__(self):
        self.name = "Test Student"
        self.events: list[dict] = []
        self.data: dict = {}
        self.version = 0
        self.released = False

    def count(self, endpoint: str) -> int:
        return sum(event["path"] == endpoint for event in self.events)

    def route(self, route):
        request = route.request
        headers = {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "content-type",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        }
        if request.method == "OPTIONS":
            route.fulfill(status=204, headers=headers)
            return
        path = urlsplit(request.url).path
        body = json.loads(request.post_data or "{}")
        self.events.append({"path": path, "body": body})
        if path == "/check":
            answer = {"ok": not self.released, "name": self.name}
        elif path == "/sync":
            if "data" in body:
                self.data = body["data"]
                self.version += 1
            answer = {"ok": True, "ver": self.version, "data": self.data}
        elif path == "/release":
            self.released = True
            answer = {"ok": True}
        elif path == "/img":
            answer = {"ok": True, "items": []}
        else:
            route.fulfill(status=404, json={"ok": False}, headers=headers)
            return
        route.fulfill(status=200, json=answer, headers=headers)


def write_fixture(source: Path, destination: Path, meta: dict):
    text = source.read_text(encoding="utf-8")
    encoded = json.dumps(meta, ensure_ascii=False).replace("</", "<\\/")
    text, count = re.subn(
        r'(<script\b[^>]*\bid=["\']meta["\'][^>]*>).*?(</script>)',
        lambda match: match[1] + encoded + match[2], text, count=1, flags=re.S,
    )
    assert count == 1
    destination.write_text(text, encoding="utf-8")


def test_activation() -> dict:
    # Generate a test-only signing pair in memory. No production key is used.
    code = """const c = require('node:crypto');
    const {publicKey, privateKey} = c.generateKeyPairSync('ec', {namedCurve:'prime256v1'});
    const signature = c.sign('sha256', Buffer.from('SMR|surgery|1|ABCDEFGH'),
      {key: privateKey, dsaEncoding:'ieee-p1363'}).toString('base64url');
    console.log(JSON.stringify({public_key:publicKey.export({format:'jwk'}),
      token:'ABCDEFGH.' + signature}));"""
    return json.loads(subprocess.check_output(["node", "-e", code], text=True))


class App:
    def __init__(self, browser, path: Path, viewport: dict, name: str, shots: Path,
                 seed_extra: dict | None = None, backend: MockAccount | None = None):
        self.path = path
        self.meta = metadata(path)
        self.seed, self.topic, self.keys = fixture(self.meta)
        self.seed.update(seed_extra or {})
        self.backend = backend
        self.context = browser.new_context(viewport=viewport, device_scale_factor=1)
        self.errors: list[str] = []
        self.external: list[str] = []
        self.name = name
        self.shots = shots / name
        self.shots.mkdir(parents=True, exist_ok=True)

        def route_request(route):
            if backend and route.request.url.startswith(TEST_SERVER + "/"):
                backend.route(route)
            elif route.request.url.startswith(("https://", "http://")):
                self.external.append(route.request.url)
                route.abort()
            else:
                route.continue_()

        self.context.route("**/*", route_request)
        payload = json.dumps(self.seed)
        # Seed once. Reloads must exercise actual persisted state, not re-seed it.
        self.context.add_init_script(f"""(() => {{
          if (!localStorage.getItem('_srr_smoke_seeded')) {{
            const values = {payload};
            for (const [key, value] of Object.entries(values)) localStorage.setItem(key, value);
            localStorage.setItem('_srr_smoke_seeded', '1');
          }}
        }})()""")
        self.page: Page = self.context.new_page()
        self.page.on("pageerror", lambda error: self.errors.append(error.stack or str(error)))
        try:
            self.page.goto(path.as_uri(), wait_until="domcontentloaded", timeout=60000)
            expect(self.page.locator("#home")).to_be_visible(timeout=20000)
            expect(self.page.locator("#welc")).to_be_visible(timeout=6000)
            assert self.page.locator("#welc .wt").inner_text().strip(), "Opening welcome is empty"
            if backend:
                expect(self.page.locator("#welc .wt")).to_contain_text(backend.name)
            self.shot("welcome")
            if name == "phone":
                self.page.wait_for_function("!document.getElementById('welc')", timeout=6500)
            else:
                self.page.locator("#welcClose").click()
                self.page.wait_for_function("!document.getElementById('welc')", timeout=3000)
            self.page.evaluate("document.fonts.ready")
            self.saved = self.snapshot()
            self.book_digest = self.protected_book_digest()
        except Exception as error:
            try:
                self.shot("startup-failure")
                (self.shots / "startup-errors.json").write_text(json.dumps({
                    "error": str(error), "javascript_errors": self.errors,
                    "url": self.page.url,
                }, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                pass
            self.context.close()
            raise AssertionError(f"Startup failed: {error}\nJavaScript errors: {self.errors}") from error

    def protected_book_digest(self):
        return self.page.evaluate("""async () => {
          const text = document.getElementById('bookPages').content.textContent;
          const sum = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
          return [...new Uint8Array(sum)].map(x=>x.toString(16).padStart(2,'0')).join('');
        }""")

    def assert_book_unchanged(self):
        assert self.protected_book_digest() == self.book_digest, "UI language changed book content"
        assert self.page.locator("#pages .bk").first.evaluate("el => getComputedStyle(el).direction") == "ltr", "Medical book pages must remain LTR"

    def snapshot(self) -> dict:
        return self.page.evaluate("keys => Object.fromEntries(keys.map(k => [k, JSON.parse(localStorage.getItem(k))]))", list(KEEP))

    def assert_saved(self):
        assert self.snapshot() == self.saved, f"{self.name}: navigation changed saved notes or manual reading progress"

    def assert_clean(self):
        assert not self.errors, f"{self.name}: JavaScript errors: {self.errors}"
        sensitive = [url for url in self.external if re.search(r"/(activate|release|sync|trial|check)(?:[/?]|$)", url)]
        assert not sensitive, f"Local file QA attempted a backend request: {sensitive}"

    def shot(self, name: str):
        self.page.screenshot(path=str(self.shots / f"{name}.png"), full_page=False, animations="disabled")

    def assert_no_overflow(self):
        dimensions = self.page.evaluate("""() => {
          const app = document.getElementById('app');
          const view = [...document.querySelectorAll('.view')].find(v => !v.hidden);
          return {width: innerWidth, document: document.documentElement.scrollWidth,
            app: app.scrollWidth, view: view && view.id,
            viewWidth: view && view.clientWidth, viewScroll: view && view.scrollWidth};
        }""")
        assert dimensions["document"] <= dimensions["width"] + 2, f"Document overflow: {dimensions}"
        assert dimensions["app"] <= dimensions["width"] + 2, f"App overflow: {dimensions}"
        if dimensions["view"] != "reader":
            assert dimensions["viewScroll"] <= dimensions["viewWidth"] + 2, f"View overflow: {dimensions}"

    def close_sheet(self):
        if self.page.locator("#lectureVideoDialog").is_visible():
            self.page.locator("#lectureVideoClose").click()
            expect(self.page.locator("#lectureVideoDialog")).to_be_hidden()
        if self.page.locator("#sheet").is_visible():
            self.page.locator("#sheetX").click()
            expect(self.page.locator("#sheet")).to_be_hidden()

    def reader_chrome(self):
        if not self.page.locator("#reader").is_visible():
            return
        if self.page.locator("#app").evaluate("el => el.classList.contains('imm')"):
            # A normal tap in the page gutter restores immersive reader chrome.
            rect = self.page.locator("#scroller").bounding_box()
            assert rect
            self.page.mouse.click(rect["x"] + 12, rect["y"] + 35)
            expect(self.page.locator("#app")).not_to_have_class(re.compile(r"\bimm\b"))

    def nav(self, destination: str):
        self.close_sheet()
        self.reader_chrome()
        selector = f'#tabs [data-go="{destination}"]'
        if self.page.locator(selector).is_visible():
            self.page.locator(selector).click()
        else:
            sidebar = self.page.locator(f'#sideNav [data-go="{destination}"]').first
            if sidebar.is_visible():
                sidebar.click()
            else:
                # Reader chrome has a back button even on a small phone.
                self.page.locator("#backBtn").click()
                self.page.locator(selector).click()
        expect(self.page.locator(f"#{destination}")).to_be_visible()

    def action(self, host: str, name: str):
        self.page.locator(f'#{host} [data-srr-action="{name}"]').first.click()

    def language(self, language: str):
        self.nav("more")
        self.action("more", "language")
        self.page.locator(f'[data-ui-lang="{language}"]').click()
        expect(self.page.locator("#app")).to_have_attribute("lang", language)
        assert self.page.evaluate("localStorage.getItem('srr-lang')") == language
        self.close_sheet()

    def study_mode(self, mode: str):
        self.nav("more")
        self.action("more", "appearance")
        self.page.locator(f'[data-study-look="{mode}"]').click()
        self.close_sheet()

    def chapter_topic(self, topic: dict):
        self.nav("chapters")
        all_filter = self.page.locator('[data-ch-filter="all"]')
        all_filter.click()
        card = self.page.locator(f'details[data-chapter="{topic["ch"]}"]')
        if card.get_attribute("open") is None:
            card.locator("summary").click()
        self.page.locator(f'#chaptersWrap .srr-ch-topic[data-book-page="{topic["p"]}"]').first.click()
        expect(self.page.locator("#reader")).to_be_visible()
        self.page.wait_for_function("key => localStorage.getItem('srr-page') === key", arg=self.keys[topic["p"] - 1])
        self.reader_chrome()

    def close(self):
        self.context.close()


def assert_phone_home_layout(app: App):
    page = app.page
    boxes = page.evaluate("""() => Object.fromEntries(Object.entries({
      hero: '.srr-home-hero', card: '#home .hm-card', cover: '#hmCover',
      miniature: '#coverMini', copy: '#home .hm-card .hm-ti',
      footer: '#home .srr-book-footer', progress: '#home .srr-book-progress',
      button: '#coverBtn'
    }).map(([name, selector]) => {
      const element = document.querySelector(selector);
      return [name, element && element.getBoundingClientRect().toJSON()];
    }))""")
    assert all(box and box["width"] > 0 and box["height"] > 0 for box in boxes.values()), f"Missing textbook layout area: {boxes}"
    hero, card, cover, miniature, copy, footer, progress, button = (boxes[key] for key in ("hero", "card", "cover", "miniature", "copy", "footer", "progress", "button"))
    assert card["top"] >= hero["bottom"] + 8, f"Textbook card overlaps the phone hero: {boxes}"
    assert abs(cover["width"] / cover["height"] / (816 / 1152) - 1) < .04, f"Book cover is distorted: {cover}"
    minimum_cover_share = .24 if page.viewport_size["height"] <= 680 else .26
    assert cover["width"] >= card["width"] * minimum_cover_share, f"Approved textbook cover is too small beside its card: {boxes}"
    for edge in ("left", "top"):
        assert miniature[edge] >= cover[edge] - 2 and cover[edge] >= card[edge] - 1, f"Book cover lies outside its frame/card: {boxes}"
    for edge in ("right", "bottom"):
        assert miniature[edge] <= cover[edge] + 2 and cover[edge] <= card[edge] + 1, f"Book cover is clipped: {boxes}"
    assert copy["left"] >= cover["right"] - 1, f"Textbook text overlaps the book cover: {boxes}"
    assert footer["top"] >= max(copy["bottom"], cover["bottom"]) - 1, f"Textbook footer overlaps its cover or text: {boxes}"
    assert progress["bottom"] <= button["top"] + 1 and button["bottom"] <= card["bottom"] + 1, f"Textbook progress/action overlap or leave the card: {boxes}"
    assert min(progress["width"], button["width"]) >= card["width"] * .8, f"Phone textbook controls should use the card width: {boxes}"
    utilities = page.locator("#home .srr-phone-utilities > button")
    expect(utilities).to_have_count(4)
    assert utilities.evaluate_all("elements => elements.map(element => element.dataset.srrAction)") == ["progress", "sync", "subscription", "help"]
    compact = page.evaluate("""() => {
      const home = document.getElementById('home'), homeBox = home.getBoundingClientRect();
      const navigationTop = document.getElementById('tabs').getBoundingClientRect().top;
      const buttons = [...home.querySelectorAll('.srr-primary-tools > button,.srr-secondary-tools > button,.srr-phone-utilities > button')];
      return {height:home.clientHeight, scroll:home.scrollHeight, top:homeBox.top,
        bottom:navigationTop, width:innerWidth,
        buttons:buttons.map(button=>({text:button.textContent.trim(),...button.getBoundingClientRect().toJSON()}))};
    }""")
    assert compact["scroll"] <= compact["height"] + 2, f"Phone Home must fit one screen: {compact}"
    assert len(compact["buttons"]) == 12, f"Phone Home needs twelve study/access buttons: {compact}"
    assert -1 <= compact["bottom"] - max(button["bottom"] for button in compact["buttons"]) <= 20, f"Phone Home leaves unused space below its shortcuts: {compact}"
    assert all(button["height"] >= 44 and button["width"] >= 44 and button["top"] >= compact["top"] - 1 and button["bottom"] <= compact["bottom"] + 1 and button["left"] >= -1 and button["right"] <= compact["width"] + 1 for button in compact["buttons"]), f"Phone shortcuts are too small, clipped or covered by navigation: {compact}"
    for selector in ("#homeNotesCard", "#home .srr-side-column", "#home .srr-home-explore", "#dailyBtn"):
        expect(page.locator(selector)).to_be_hidden()


def navigation_and_layout(app: App):
    page = app.page
    actual = page.locator("#tabs > button").evaluate_all("els => els.map(el => el.dataset.go)")
    assert actual == list(NAV), f"Unexpected mobile navigation: {actual}"
    assert page.locator("#home .srr-primary-tools button").count() == 4
    assert page.locator("#home .srr-secondary-tools button").count() == 4
    phone = page.viewport_size["width"] < 768
    for control in ("rrTool", "drTool", "osceTool", "hlTool", "contBtn"):
        expect(page.locator(f"#{control}")).to_be_visible()
    expect(page.locator('.srr-hero-art image')).to_have_attribute("href", "img/cover4.jpg")
    expect(page.locator('#home .srr-book-art')).to_have_count(0)
    if phone:
        assert_phone_home_layout(app)
        if app.name == "phone":
            original_viewport = dict(page.viewport_size)
            try:
                for width, height in ((390, 844), (375, 812)):
                    page.set_viewport_size({"width": width, "height": height})
                    page.evaluate("async () => {await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame)}")
                    assert_phone_home_layout(app)
                    app.assert_no_overflow()
                    app.shot(f"home-{width}x{height}")
            finally:
                page.set_viewport_size(original_viewport)
                page.evaluate("async () => {await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame)}")
            assert_phone_home_layout(app)
    else:
        expect(page.locator("#homeNotesCard")).to_be_visible()
        expect(page.locator("#dailyBtn")).to_be_visible()
        expect(page.locator("#recentLecturesCard")).to_be_visible()
        expect(page.locator("#home .srr-phone-utilities")).to_be_hidden()
    expect(page.locator("#homeNotesList")).to_contain_text("Preserve this study note")
    assert page.locator("#recentLecturesList .srr-recent-lecture").count() == 3
    app.assert_no_overflow()
    app.shot("home")
    for destination in ("chapters", "study", "more", "qbank", "home"):
        app.nav(destination)
        assert page.locator(f"#{destination}").inner_text().strip(), f"Empty {destination} view"
        app.assert_no_overflow()
        if destination != "qbank":
            app.shot(destination)
    if phone:
        for action in ("progress", "sync", "subscription", "help"):
            app.nav("home")
            page.locator(f'#home .srr-phone-utilities [data-srr-action="{action}"]').click()
            expect(page.locator("#progress" if action == "progress" else "#sheet")).to_be_visible()
            if action != "progress":
                assert page.locator("#sheetBody").inner_text().strip(), f"Empty Home {action} panel"
                if action == "sync":
                    expect(page.locator("#syncGo")).to_be_visible()
                elif action == "help":
                    expect(page.locator('#sheetBody [data-srr-action="welcome-preview"]')).to_be_visible()
                app.close_sheet()
        app.nav("home")
    app.assert_saved()


def reader_and_personal_pages(app: App):
    page = app.page
    app.nav("home")
    # Resume must use the saved page key after a user page shifts reader indices.
    page.locator("#contBtn").click()
    expect(page.locator("#reader")).to_be_visible()
    expected = app.seed["srr-page"]
    page.wait_for_function("key => localStorage.getItem('srr-page') === key", arg=expected)
    app.reader_chrome()
    app.shot("reader")
    app.chapter_topic(app.topic)
    assert page.locator("#pages .upage").count() == 1
    # Inserting a note page through the actual toolbar must not shift book links.
    if not page.locator("#upBtn").is_visible():
        page.locator('#readerNav [data-srr-action="reader-tools"]').click()
    page.locator("#upBtn").click()
    page.locator('#penFly [data-up="add"][data-ls="1"]').click()
    expect(page.locator("#pages .upage")).to_have_count(2)
    personal_key = page.evaluate("localStorage.getItem('srr-page')")
    assert personal_key.startswith("u"), f"New personal page was not selected: {personal_key}"
    app.nav("home")
    page.locator("#contBtn").click()
    expect(page.locator("#reader")).to_be_visible()
    page.wait_for_function("key => localStorage.getItem('srr-page') === key", arg=personal_key)
    app.chapter_topic(app.topic)
    app.assert_saved()


def study_tools(app: App):
    page = app.page
    app.nav("study")
    page.locator('#study [data-go="cards"]').first.click()
    expect(page.locator("#cards")).to_be_visible()
    card_typography(app)
    page.locator("#fcCard").click()
    expect(page.locator("#fcCard")).to_have_class(re.compile(r"\bflip\b"))
    page.locator("#fcYes").click()
    assert page.evaluate("Object.keys(JSON.parse(localStorage.getItem('srr-known') || '{}')).length") > 0
    app.nav("study")
    page.locator('#study [data-go="lectures"]').first.click()
    expect(page.locator("#lectures")).to_be_visible()
    assert page.locator("#lcWrap").inner_text().strip()
    for action in ("rapid", "drugs"):
        app.nav("study")
        app.action("study", action)
        expect(page.locator("#reader")).to_be_visible()
        app.reader_chrome()
    app.nav("study")
    app.action("study", "osce")
    expect(page.locator("#chapters")).to_be_visible()
    station_list = page.locator('details[data-chapter="18"]')
    expect(station_list).to_have_js_property("open", True)
    station_list.locator('.srr-ch-topic:not(.srr-ch-cover)[data-book-page]').first.click()
    expect(page.locator("#reader")).to_be_visible()
    app.reader_chrome()
    app.nav("study")
    app.action("study", "notes")
    expect(page.locator("#sheet")).to_be_visible()
    expect(page.locator("#sheetBody .srr-notes-panel")).to_be_visible()
    expect(page.locator("#sheetBody #syncBar, #sheetBody #syncGo")).to_have_count(0)
    for tab, expected_text in (("h", "Saved study text"), ("n", "Preserve this study note")):
        page.locator(f'#sheetBody [data-ht="{tab}"]').click()
        expect(page.locator(f'#sheetBody [data-ht="{tab}"]')).to_have_class(re.compile(r"\bon\b"))
        expect(page.locator('#sheetBody [data-ht="n"] span')).to_have_text("1")
        expect(page.locator('#sheetBody [data-ht="h"] span')).to_have_text("1")
        expect(page.locator("#sheetBody .hli[data-pi]")).to_have_count(1)
        expect(page.locator("#sheetBody .hli[data-pi]")).to_contain_text(expected_text)
        expect(page.locator("#sheetBody #syncBar, #sheetBody #syncGo")).to_have_count(0)
        app.assert_saved()
    expect(page.locator("#sheetBody .hli[data-pi]")).to_contain_text("Saved study text")
    app.shot("notes-organized")
    app.close_sheet()
    app.assert_saved()


def card_typography(app: App):
    minimum = 26 if app.page.viewport_size["width"] >= 768 else 22
    sizes = app.page.locator("#fcCard .tx").evaluate_all("els => els.map(e => parseFloat(getComputedStyle(e).fontSize))")
    assert len(sizes) == 2 and min(sizes) >= minimum, f"Flashcard text too small: {sizes}; expected {minimum}px"
    for face in ("q", "a"):
        text = app.page.locator(f"#fcCard .face.{face} .tx")
        dimensions = text.evaluate("e => ({width:e.clientWidth,scroll:e.scrollWidth,font:getComputedStyle(e).fontFamily})")
        assert dimensions["scroll"] <= dimensions["width"] + 2, f"Flashcard text clips horizontally: {dimensions}"
        assert "sans" in dimensions["font"].lower() or "arial" in dimensions["font"].lower(), dimensions


def language_and_contact(app: App):
    page = app.page
    expect(page.locator("#app")).to_have_attribute("lang", "ar")
    assert page.evaluate("localStorage.getItem('srr-lang')") == "ar", "Arabic must be the device default"
    expect(page.locator("#contK")).to_contain_text(re.compile(r"[\u0600-\u06ff]"))
    app.nav("more")
    app.action("more", "about")
    expect(page.locator("#sheetBody")).to_contain_text("ارجا")
    expect(page.locator(".srr-contact-phone")).to_contain_text("0116984258")
    assert "عبدالجليل" not in page.locator(".srr-contact-actions").locator("..").inner_text()
    app.close_sheet()
    app.language("en")
    app.action("more", "about")
    expect(page.locator("#sheetBody")).to_contain_text("Dr. Arja")
    expect(page.locator(".srr-contact-phone")).to_contain_text("0116984258")
    app.close_sheet()
    app.nav("study")
    page.locator('#study [data-go="cards"]').first.click()
    question = page.locator("#fcCard .face.q .tx").inner_text()
    app.language("ar")
    app.nav("study")
    page.locator('#study [data-go="cards"]').first.click()
    assert page.locator("#fcCard .face.q .tx").inner_text() == question, "Changing interface language changed a medical flashcard"
    app.assert_book_unchanged()
    app.language("en")
    page.reload(wait_until="domcontentloaded")
    page.wait_for_function("!document.getElementById('welc')", timeout=6500)
    expect(page.locator("#app")).to_have_attribute("lang", "en")
    app.assert_book_unchanged()
    app.assert_saved()


def installation_guide(app: App):
    page = app.page
    app.nav("more")
    app.action("more", "install")
    expect(page.locator("#install")).to_be_visible()
    expect(page.locator("#installWrap h2")).to_have_text("Install the App")
    for platform in ("android", "ios", "desktop"):
        page.locator(f'[data-install-platform="{platform}"]').click()
        expect(page.locator(f'[data-install-platform="{platform}"]')).to_have_attribute("aria-selected", "true")
        image = page.locator(".srr-install-figure img")
        expect(image).to_have_attribute("src", f"img/install-{platform}.png")
        image.scroll_into_view_if_needed()
        expect(image).to_be_visible()
        page.wait_for_function("() => {const image=document.querySelector('.srr-install-figure img');return image.complete && image.naturalWidth>0}")
        assert len(image.get_attribute("alt") or "") > 30, "Install illustration needs explanatory alt text"
        assert page.locator(".srr-install-step").count() >= 4
        assert len(page.locator("#installPlatformPanel").inner_text()) > 200
        app.assert_no_overflow()
        app.shot("install-" + platform)
    page.locator('[data-install-platform="desktop"]').focus()
    page.keyboard.press("Home")
    expect(page.locator('[data-install-platform="android"]')).to_have_attribute("aria-selected", "true")
    assert not page.locator("[data-install-now]").count(), "File preview must not pretend it can install"
    app.assert_saved()


def topic_video_coming_soon(app: App):
    page = app.page
    assert not app.meta.get("videos"), "This baseline intentionally has no uploaded recordings"
    app.nav("study")
    page.locator('#study [data-go="lectures"]').first.click()
    expected = len([topic for topic in app.meta["topics"] if topic.get("p")])
    assert page.locator(".srr-video-card").count() == expected, "Each topic needs one lecture entry"
    assert not page.locator("#lcWrap audio, #lcWrap video").count()
    assert page.locator(".srr-video-open:disabled").count() == expected
    target = page.locator(f'[data-video-topic="{app.topic["id"]}"] .srr-video-poster')
    target.click()
    expect(page.locator("#lectureVideoDialog")).to_be_visible()
    expect(page.locator("#lectureVideoTitle")).to_have_text(app.topic["title"])
    assert not page.locator("#lectureVideoDialog video").count(), "Coming-soon topics must not contain fake video"
    app.shot("lecture-coming-soon")
    page.keyboard.press("Escape")
    expect(page.locator("#lectureVideoDialog")).to_be_hidden()
    app.chapter_topic(app.topic)
    page.locator("#lisBtn").click()
    expect(page.locator("#lectureVideoTitle")).to_have_text(app.topic["title"])
    app.close_sheet()
    app.assert_saved()


def account_panels(app: App):
    page = app.page
    app.nav("more")
    app.action("more", "sync")
    expect(page.locator("#sheetT")).to_have_text("Sync")
    expect(page.locator("#syncGo")).to_be_visible()
    expect(page.locator("#syncGo")).to_be_disabled()
    assert not page.locator("#sheetBody #srrDeviceCode, #sheetBody #relGo, #sheetBody #changeDeviceGo").count(), "Device controls leaked into Sync"
    app.close_sheet()
    app.action("more", "subscription")
    expect(page.locator("#srrDeviceCode")).to_be_visible()
    expect(page.locator("#changeDeviceGo")).to_be_visible()
    expect(page.locator("#changeDeviceGo")).to_be_disabled()
    expect(page.locator("#relGo")).to_be_visible()
    expect(page.locator("#relGo")).to_be_disabled()
    assert not page.locator("#sheetBody #syncGo").count(), "Sync action belongs to Sync"
    app.shot("subscription")
    app.close_sheet()
    app.assert_saved()


def selected_contrast(app: App):
    page = app.page
    for mode in ("day", "eye", "night"):
        app.study_mode(mode)
        app.nav("qbank")
        page.locator('[data-k="pool"] [data-v="unused"]').click()
        selector = '#qbWrap .sh h3, #qbWrap .seg button.on b, #qbWrap .seg button.on span, #qbWrap .qbpool button.on b, #qbWrap .qbpool button.on span, #qbGo, #qbGoS'
        report = page.locator(selector).evaluate_all(CONTRAST_REPORT_JS)
        assert report and all(row["ratio"] >= 4.5 and row["opacity"] == "1" for row in report), f"Low-contrast QBank headings or selected labels in {mode}: {report}"
        app.shot("qbank-" + mode)
    app.study_mode("day")
    # Restore the single-question regression seed after reviewing the Unused pool.
    app.nav("qbank")
    page.locator('[data-k="pool"] [data-v="all"]').click()


def reader_tool_panels(app: App):
    page = app.page
    app.chapter_topic(app.topic)
    if not page.locator("#hlPen").is_visible():
        page.locator('#readerNav [data-srr-action="reader-tools"]').click()
    for button in ("hlPen", "inkBtn", "upBtn"):
        page.locator("#" + button).click()
        expect(page.locator("#penFly")).to_be_visible()
        box = page.locator("#penFly").bounding_box()
        viewport = page.viewport_size
        assert box and box["x"] >= -1 and box["y"] >= -1 and box["x"] + box["width"] <= viewport["width"] + 1 and box["y"] + box["height"] <= viewport["height"] + 1, f"Reader tool panel escapes viewport: {box}, {viewport}"
        if button == "hlPen":
            app.shot("reader-highlight-tools")
        page.locator("#" + button).click()
    app.assert_saved()


def assert_shell_contrast(app: App, text_selector: str, icon_selector: str, label: str):
    for selector, minimum, kind in ((text_selector, 4.5, "text"), (icon_selector, 3, "icons")):
        report = app.page.locator(selector).evaluate_all(CONTRAST_REPORT_JS)
        assert report, f"No visible {label} {kind} were measured"
        bad = [row for row in report if not row["backgrounds"] or row["ratio"] < minimum or row["opacity"] != "1"]
        assert not bad, f"Low-contrast night {label} {kind}: {bad}"


def night_shell_contrast(app: App):
    page = app.page
    assert page.locator("#app").evaluate("element => element.classList.contains('srr-night')")
    original_language = page.locator("#app").get_attribute("lang")
    if original_language != "ar":
        app.language("ar")
    app.nav("more")
    assert_shell_contrast(app,
        '#more .srr-page-head .srr-eyebrow, #more .srr-page-head p, #more .srr-setting-group>h3, #more .srr-setting-group>h4, #more .srr-setting-row b, #more .srr-setting-row small',
        '#more .srr-setting-row>svg', "More")
    app.shot("more-night")
    app.nav("home")
    assert_phone_home_layout(app)
    assert_shell_contrast(app, '#home .hm-t>b', '#home .hm-t>svg', "Home shortcuts")
    app.shot("home-night")
    app.nav("chapters")
    assert_shell_contrast(app,
        '#chaptersWrap .srr-page-head .srr-eyebrow, #chaptersWrap .srr-page-head p, #chaptersWrap .srr-text-link',
        '#chaptersWrap .srr-searchfield>svg, #chaptersWrap .srr-text-link>svg', "Chapters")
    app.nav("study")
    assert_shell_contrast(app,
        '#studyWrap .srr-page-head .srr-eyebrow, #studyWrap .srr-page-head p, #studyWrap .srr-tool-card h3, #studyWrap .srr-tool-card p, #studyWrap .srr-text-link',
        '#studyWrap .srr-tool-card>svg', "Study")
    app.nav("more")
    app.action("more", "progress")
    assert_shell_contrast(app,
        '#progressWrap .srr-page-head .srr-eyebrow, #progressWrap .srr-page-head p, #progressWrap .srr-text-link',
        '#progressWrap .srr-stat>svg, #progressWrap .srr-text-link>svg', "Progress")
    app.nav("study")
    page.locator('#study [data-go="lectures"]').first.click()
    assert_shell_contrast(app,
        '#lcWrap .srr-page-head .srr-eyebrow, #lcWrap .srr-page-head p, #lcWrap .srr-video-summary p',
        '#lcWrap .srr-searchfield>svg', "Lectures")
    app.nav("more")
    app.action("more", "install")
    assert_shell_contrast(app,
        '#installWrap .srr-page-head .srr-eyebrow, #installWrap .srr-page-head p, #installWrap .srr-install-tabs button span, #installWrap .srr-install-tabs button small',
        '#installWrap .srr-install-tabs button>svg', "Install")
    if original_language != "ar":
        app.language(original_language)
    app.nav("home")
    app.assert_saved()


def more_and_appearance(app: App):
    page = app.page
    for action in ("progress", "sync", "offline", "reader-preferences", "subscription", "help", "about"):
        app.nav("more")
        app.action("more", action)
        if action == "progress":
            expect(page.locator("#progress")).to_be_visible()
            app.shot("progress")
        else:
            expect(page.locator("#sheet")).to_be_visible()
            assert len(page.locator("#sheetBody").inner_text().strip()) > 20, f"Empty {action} panel"
            app.close_sheet()
    app.nav("more")
    app.action("more", "appearance")
    page.locator('[data-app-look="night"]').click()
    page.wait_for_function("localStorage.getItem('srr-hmode') === 'night'")
    page.locator('[data-reader-look="eye"]').click()
    page.wait_for_function("localStorage.getItem('srr-bmode') === 'eye'")
    app.close_sheet()
    app.assert_saved()
    # Theme preference and saved study work must survive a genuine reload.
    page.reload(wait_until="domcontentloaded")
    page.wait_for_function("!document.getElementById('welc')", timeout=6000)
    assert page.evaluate("localStorage.getItem('srr-hmode')") == "night"
    assert page.evaluate("localStorage.getItem('srr-bmode')") == "eye"
    app.assert_saved()
    night_shell_contrast(app)


def question_bank(app: App):
    page = app.page
    app.nav("qbank")
    expect(page.locator("#qbGo")).to_be_enabled()
    page.locator("#qbGo").click()
    page.locator('#qbank [data-o="0"]').click()
    page.locator("#qbSub").click()
    expect(page.locator("#qbank .qbe")).to_be_visible()
    current = page.evaluate("JSON.parse(localStorage.getItem('srr-qbcur'))")
    page.locator("#qbank .qblink[data-p]").click()
    expect(page.locator("#reader")).to_be_visible()
    app.nav("qbank")
    expect(page.locator("#qbank .qbe")).to_be_visible()
    resumed = page.evaluate("JSON.parse(localStorage.getItem('srr-qbcur'))")
    assert resumed["ids"] == current["ids"] and resumed["ans"] == current["ans"], "Opening the book lost the active test"
    page.locator("#qbEnd2").click()
    expect(page.locator("#qbBack")).to_be_visible()
    tests = page.evaluate("JSON.parse(localStorage.getItem('srr-qbtests'))")
    assert len(tests) == 1 and len(tests[0]["ids"]) == 1
    app.assert_saved()


def locked_access(app: App):
    page = app.page
    assert not app.meta.get("review"), "Student docs build accidentally contains review access"
    locked_pages = page.locator("#pages .pw.lk").count()
    assert locked_pages > 0, "Student build did not lock subscriber-only pages"
    app.nav("chapters")
    free = set(app.meta["access"].get("free_topics", []))
    locked_topic = next(t for t in app.meta["topics"] if t.get("p") and t["id"] not in free)
    card = page.locator(f'details[data-chapter="{locked_topic["ch"]}"]')
    if card.get_attribute("open") is None:
        card.locator("summary").click()
    page.locator(f'#chaptersWrap .srr-ch-topic[data-book-page="{locked_topic["p"]}"]').first.click()
    page.wait_for_function("!document.getElementById('reader').hidden || !document.getElementById('sheet').hidden")
    # A locked topic may explain access in a sheet or open its locked reader page.
    if page.locator("#reader").is_visible():
        section_id = app.meta["pages"][locked_topic["p"] - 1]["id"]
        target = page.locator("#pages .pw").filter(has=page.locator(f'section[data-id="{section_id}"]'))
        expect(target).to_have_class(re.compile(r"\blk\b"))
    else:
        assert page.locator("#sheetBody").inner_text().strip()
    app.nav("more")
    app.action("more", "subscription")
    expect(page.locator("#sheet")).to_be_visible()
    if page.locator("#chCode").is_visible():
        page.locator("#chCode").click()
    expect(page.locator("#actIn")).to_be_visible()
    page.locator("#actIn").fill("SMR")
    page.locator("#actGo").click()
    expect(page.locator("#actMsg")).not_to_be_empty()
    app.close_sheet()
    app.action("more", "appearance")
    page.locator('[data-app-look="night"]').click()
    app.close_sheet()
    assert page.locator("#pages .pw.lk").count() == locked_pages, "Changing appearance unlocked student content"
    app.context.set_offline(True)
    app.nav("study")
    app.assert_no_overflow()
    app.assert_saved()
    app.shot("offline-study")


def activated_account(app: App):
    page, backend = app.page, app.backend
    assert backend is not None
    assert not page.locator("#pages .pw.lk").count(), "Signed fixture did not activate the subscriber book"
    expect(page.locator("#homeName")).to_contain_text(backend.name)
    app.language("en")
    app.action("more", "sync")
    expect(page.locator("#syncGo")).to_be_enabled(timeout=10000)
    assert not page.locator("#sheetBody #srrDeviceCode, #sheetBody #relGo, #sheetBody #changeDeviceGo").count()
    before = backend.count("/sync")
    with page.expect_response(lambda response: response.url == TEST_SERVER + "/sync" and response.request.method == "POST"):
        page.locator("#syncGo").click()
    expect(page.locator("#syncGo")).to_be_enabled(timeout=10000)
    assert backend.count("/sync") > before, "Sync now did not issue a sync request"
    app.close_sheet()
    app.action("more", "subscription")
    expect(page.locator("#srrDeviceCode")).to_have_value("ABCD-EFGH")
    expect(page.locator("#sheetBody")).to_contain_text("SMR-TEST-TEST")
    expect(page.locator("#sheetBody")).to_contain_text(backend.name)
    expect(page.locator("#changeDeviceGo")).to_be_enabled()
    expect(page.locator("#relGo")).to_be_enabled()
    page.locator("#changeDeviceGo").click()
    expect(page.locator("#srrChangeDeviceHelp")).to_be_visible()
    page.locator("#relGo").click()
    expect(page.locator("#relGo")).to_have_attribute("data-sure", "1")
    assert backend.count("/release") == 0, "First click removed activation without confirmation"
    app.shot("device-release-confirmation")
    page.locator("#relGo").click()
    page.wait_for_function("!localStorage.getItem('srr-code')", timeout=15000)
    page.wait_for_function("document.querySelectorAll('#pages .pw.lk').length > 0", timeout=15000)
    page.wait_for_function("!document.getElementById('welc')", timeout=6500)
    assert backend.count("/release") == 1
    release_index = next(i for i, event in enumerate(backend.events) if event["path"] == "/release")
    assert release_index > 0 and backend.events[release_index - 1]["path"] == "/sync", "Release must complete sync before removing activation"
    app.assert_saved()


def uploaded_topic_videos(app: App):
    page = app.page
    first, second, third = [topic for topic in app.meta["topics"] if topic.get("p")][:3]
    app.language("en")
    app.nav("home")
    recent = page.locator("#recentLecturesList .srr-recent-lecture")
    expect(recent).to_have_count(2)
    expect(recent.first).to_have_attribute("data-lecture-topic", third["id"])
    app.nav("study")
    page.locator('#study [data-go="lectures"]').first.click()
    expect(page.locator(f'[data-video-topic="{second["id"]}"]')).to_have_class(re.compile(r"\bis-coming\b"))
    first_card = page.locator(f'[data-video-topic="{first["id"]}"]')
    first_card.locator(".srr-video-open").click()
    video = page.locator("#topicLectureVideo")
    expect(video).to_have_attribute("src", TEST_SERVER + "/video/first.mp4")
    assert video.get_attribute("controls") is not None and video.get_attribute("playsinline") is not None
    page.locator("#lectureVideoSpeed").select_option("1.5")
    assert video.evaluate("element => element.playbackRate") == 1.5
    assert page.evaluate("localStorage.getItem('srr-vspeed')") == "1.5"
    app.shot("topic-video-player")
    page.locator("[data-video-book]").click()
    expect(page.locator("#reader")).to_be_visible()
    page.wait_for_function("key => localStorage.getItem('srr-page') === key", arg=app.keys[first["p"] - 1])
    app.reader_chrome()
    page.locator("#lisBtn").click()
    expect(page.locator("#topicLectureVideo")).to_have_attribute("src", TEST_SERVER + "/video/first.mp4")
    expect(page.locator("#lectureVideoSpeed")).to_have_value("1.5")
    page.keyboard.press("Escape")
    expect(page.locator("#lectureVideoDialog")).to_be_hidden()
    assert not page.locator("#lectureVideoDialog video").count(), "Closing must unload the video element"
    assert not any(url.startswith(("javascript:", "http://unsafe.invalid")) for url in app.external)
    app.assert_saved()


def actual_long_card(app: App):
    page = app.page
    decks_match = re.search(r'<script\b[^>]*\bid=["\']decks["\'][^>]*>(.*?)</script>', app.path.read_text(), re.S)
    assert decks_match
    decks = json.loads(decks_match[1])
    longest = max((card for deck in decks.values() for card in deck["cards"]), key=lambda card: len(card[2]))
    app.nav("study")
    page.locator('#study [data-go="cards"]').first.click()
    expect(page.locator("#fcCard .face.q .tx")).to_have_text(longest[1])
    page.locator("#fcCard").click()
    expect(page.locator("#fcCard .face.a .tx")).to_have_text(longest[2])
    card_typography(app)
    answer = page.locator("#fcCard .face.a")
    geometry = answer.evaluate("element => ({client:element.clientHeight,scroll:element.scrollHeight,overflow:getComputedStyle(element).overflowY})")
    assert geometry["scroll"] <= geometry["client"] + 2 or geometry["overflow"] in ("auto", "scroll"), f"Long card answer cannot scroll: {geometry}"
    app.assert_no_overflow()
    app.shot("longest-flashcard")
    app.assert_saved()


def long_card_seed(source: Path) -> dict:
    match = re.search(r'<script\b[^>]*\bid=["\']decks["\'][^>]*>(.*?)</script>', source.read_text(), re.S)
    assert match
    decks = json.loads(match[1])

    def key(topic: str, card: list) -> str:
        value = 0
        encoded = card[1].encode("utf-16-le")
        for offset in range(0, len(encoded), 2):
            value = (value * 31 + int.from_bytes(encoded[offset:offset + 2], "little")) & 0xFFFFFFFF
        alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
        digits = "0" if not value else ""
        while value:
            value, digit = divmod(value, 36)
            digits = alphabet[digit] + digits
        return topic + ":" + digits

    cards = [(topic, card) for topic, deck in decks.items() for card in deck["cards"]]
    topic, longest = max(cards, key=lambda item: len(item[1][2]))
    longest_key = key(topic, longest)
    known = {key(t, card): 1 for t, card in cards if key(t, card) != longest_key}
    return {"srr-known": json.dumps(known)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, default=ROOT / "artifact" / "index.html")
    parser.add_argument("--student", type=Path, default=ROOT / "docs" / "index.html")
    args = parser.parse_args()
    for path in (args.review, args.student):
        if not path.is_file():
            parser.error(f"Missing built app: {path}; run python3 build.py first")
    # The author's HTML is emitted separately from docs; supply its real assets
    # locally so screenshots exercise the actual book artwork rather than broken images.
    for directory in ("img", "audio", "video"):
        source, target = args.student.parent / directory, args.review.parent / directory
        if source.is_dir() and not target.exists():
            shutil.copytree(source, target)
    assert metadata(args.review).get("review"), "Author review build must declare review:true"
    shots = Path(os.environ.get("SRR_SCREENSHOTS", str(ROOT / "test-results"))).resolve()
    browser_path = os.environ.get("SRR_BROWSER_PATH") or shutil.which("chromium") or shutil.which("google-chrome")
    failures = []
    with tempfile.TemporaryDirectory(prefix="_srr-ui-fixtures-", dir=args.review.parent) as fixture_directory, sync_playwright() as pw:
        fixture_root = Path(fixture_directory)
        for directory in ("img", "audio", "video"):
            target = args.review.parent.resolve() / directory
            if target.is_dir():
                (fixture_root / directory).symlink_to(target, target_is_directory=True)
        signing = test_activation()
        account_meta = metadata(args.student)
        account_meta["access"].update({"public_key": signing["public_key"], "server": TEST_SERVER, "trial_hours": 0})
        account_path = fixture_root / "subscriber.html"
        write_fixture(args.student, account_path, account_meta)
        account_seed = {"srr-dev": "ABCD-EFGH", "srr-act": signing["token"], "srr-code": "SMR-TEST-TEST", "srr-name": "Test Student"}
        backend = MockAccount()
        video_meta = metadata(args.review)
        first, second, third = [topic for topic in video_meta["topics"] if topic.get("p")][:3]
        video_meta["videos"] = [
            {"topic": first["id"], "src": TEST_SERVER + "/video/first.mp4", "title": first["title"], "duration": 125, "publishedAt": "2026-01-01T12:00:00Z"},
            {"topic": third["id"], "src": TEST_SERVER + "/video/third.mp4", "title": third["title"], "duration": 300, "publishedAt": "2026-02-01T12:00:00Z"},
            {"topic": second["id"], "src": "javascript:window.__unsafeVideo = true"},
            {"topic": second["id"], "src": "http://unsafe.invalid/second.mp4"},
            {"topic": "unknown-topic", "src": TEST_SERVER + "/video/unknown.mp4"},
        ]
        video_path = fixture_root / "videos.html"
        write_fixture(args.review, video_path, video_meta)
        launch = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
        if browser_path:
            launch["executable_path"] = browser_path
        browser = pw.chromium.launch(**launch)
        try:
            cases = (
                ("phone", 390, 740, args.review, {}, None),
                ("tablet", 820, 1180, args.review, {}, None),
                ("desktop", 1440, 1000, args.review, {}, None),
                ("student-phone", 360, 640, args.student, {}, None),
                ("subscriber-phone", 390, 844, account_path, account_seed, backend),
                ("video-phone", 390, 844, video_path, {}, None),
                ("long-card-desktop", 1440, 1000, args.review, long_card_seed(args.review), None),
            )
            for name, width, height, path, seed_extra, account_backend in cases:
                app = None
                try:
                    app = App(browser, path.resolve(), {"width": width, "height": height}, name, shots, seed_extra, account_backend)
                    if name in ("phone", "tablet", "desktop", "student-phone"):
                        navigation_and_layout(app)
                    if name == "phone":
                        language_and_contact(app)
                        installation_guide(app)
                        account_panels(app)
                        reader_and_personal_pages(app)
                        topic_video_coming_soon(app)
                        reader_tool_panels(app)
                        study_tools(app)
                        more_and_appearance(app)
                        selected_contrast(app)
                        question_bank(app)
                    elif name == "student-phone":
                        locked_access(app)
                    elif name == "subscriber-phone":
                        activated_account(app)
                    elif name == "video-phone":
                        uploaded_topic_videos(app)
                    elif name == "long-card-desktop":
                        actual_long_card(app)
                    else:
                        installation_guide(app)
                        app.chapter_topic(app.topic)
                        app.shot("reader")
                        app.assert_saved()
                    app.assert_clean()
                    print(f"PASS {name}: UI regression checks, layout, saved data")
                except Exception as error:
                    failures.append(f"{name}: {error}")
                    if app:
                        try:
                            app.shot("failure")
                        except Exception:
                            pass
                    print(f"FAIL {name}: {error}", file=sys.stderr)
                finally:
                    if app:
                        app.close()
        finally:
            browser.close()
    if failures:
        print(f"{len(failures)} scenario(s) failed; screenshots: {shots}", file=sys.stderr)
        return 1
    print(f"All redesign smoke checks passed. Screenshots: {shots}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
