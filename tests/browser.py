"""Run the real single-file game from an isolated local HTTP origin."""

import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]


class GameHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/fact-drop/":
            return self.send_error(404)
        data = (ROOT / "index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


class BrowserCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = ThreadingHTTPServer(("127.0.0.1", 0), GameHandler)
        cls.addClassCleanup(server.server_close)
        cls.url = f"http://127.0.0.1:{server.server_port}/fact-drop/"
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.shutdown)

        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 1280, "height": 720})
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("request", lambda req: self.errors.append(req.url)
                     if req.url != self.url else None)
        self.js = self.page.evaluate
        self.press = self.page.keyboard.press

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def start(self, mode="single", race="auto", controlled=False):
        if controlled:
            # Step the game's own animation callback on demand. Keep Playwright's
            # actionability checks and the browser's layout engine on real time.
            self.page.add_init_script("""
                window.requestAnimationFrame = callback => { window.tick = callback };
                window.step = (ms = 50) => window.tick(last + ms);
                localStorage.setItem('factDropVoice', '0');
                localStorage.setItem('factDropSfxEnabled', '0');
            """)
        self.page.goto(self.url)
        self.page.select_option("#raceMode", race)
        self.page.click(f"#{mode}Mode")

    def load(self, text):
        self.page.click("#edit")
        self.page.fill("#tsv", text)
        self.page.click("#apply")
        self.assertEqual(self.page.inner_text("#error"), "")
        self.assertFalse(self.page.is_visible("#editor"))
