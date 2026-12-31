"""Exercise the teacher game without AWS credentials or provider calls."""

import http.client
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright

from test_voice_cache import S3, ServiceError
from tools import narrate, voice_cache, voice_server


def fake_record(voice, text):
    return {"audio": "SUQzLXRlc3Q=", "starts": [0] * len(text.split())}


class ServerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache = Path(tmp.name)
        self.shared = voice_cache.Cache(S3(), "test", (ServiceError,))
        self.session = voice_server.Session(self.shared, self.cache, narrate.DEFAULT_VOICES, 2)
        self.server = voice_server.serve(self.session, 0)
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.shutdown)
        self.url = "http://" + self.server.host
        provider = patch.object(narrate, "record", side_effect=fake_record)
        self.record = provider.start()
        self.addCleanup(provider.stop)

    def test_loopback_guard_and_no_file_serving(self):
        conn = http.client.HTTPConnection(self.server.host)
        self.addCleanup(conn.close)
        for path in ["/narration/cache/", "/tools/voice_server.py", "/.git/config"]:
            conn.request("GET", path)
            with conn.getresponse() as response:
                self.assertEqual(response.status, 404)
        for change in [{"Origin": "https://other.invalid"}, {"Host": "other.invalid"},
                       {"Content-Type": "text/plain"}]:
            headers = {"Origin": self.url, "Content-Type": "application/json", **change}
            conn.request("POST", "/sync", b"{}", headers)
            with conn.getresponse() as response:
                self.assertEqual(response.status, 403)
        self.record.assert_not_called()

    def test_cache_only_default_and_failed_sync_do_not_spend(self):
        self.session.remaining = 0
        result = self.session.sync("Title\nA\tB")
        self.assertEqual(result["characters"], 2)
        self.assertEqual(result["tickets"], [])
        with self.assertRaises(ValueError):
            self.session.generate("forged")
        self.session.remaining = 2
        ticket = self.session.sync("Title\nA\tB")["tickets"][0]
        with patch.object(self.shared, "missing", side_effect=ValueError("Unavailable")):
            with self.assertRaisesRegex(ValueError, "Unavailable"):
                self.session.sync("Title\nC\tD")
        with self.assertRaises(ValueError):
            self.session.generate(ticket)
        self.record.assert_not_called()

    def test_budget_is_cumulative_and_tickets_expire(self):
        session = self.session
        self.assertFalse(session.sync("Title\nA\tBB")["tickets"])
        stale = session.sync("Title\nA\tB")["tickets"][0]
        first, second = session.sync("Title\nA\tB")["tickets"]
        with self.assertRaises(ValueError):
            session.generate(stale)
        session.generate(first)
        with self.assertRaises(ValueError):
            session.generate(first)
        session.generate(second)
        result = session.sync("Title\nA\tC")
        self.assertEqual(len(result["clips"]), 1)
        self.assertEqual(result["characters"], 1)
        self.assertFalse(result["tickets"])
        self.assertEqual(self.record.call_count, 2)

    def test_browser_partial_sync_cancel_confirm_and_export(self):
        self.shared.resolve(self.cache, narrate.DEFAULT_VOICES[1], "B", generate=lambda: fake_record("", "B"))
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            page = browser.new_page()
            page.set_default_timeout(5000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.add_init_script("localStorage.setItem('factDropTSV', 'Title\\nA\\tB')")
            page.goto(self.url)
            page.click("#singleMode")
            page.click("#settingsOpen")
            page.click("#voiceSettings")
            page.click("#syncVoices")
            page.wait_for_selector("#generateVoices")
            self.assertEqual(page.evaluate("recordings.size"), 1)
            page.once("dialog", lambda dialog: dialog.dismiss())
            page.click("#generateVoices")
            self.record.assert_not_called()
            page.once("dialog", lambda dialog: dialog.accept())
            page.click("#generateVoices")
            page.wait_for_function("recordings.size === 2")
            self.record.assert_called_once_with(narrate.DEFAULT_VOICES[1], "A")
            with page.expect_download() as download:
                page.click("#saveVoices")
            clips = json.loads(download.value.path().read_bytes())
            self.assertEqual({c["text"] for c in clips}, {"A", "B"})
            page.click("#clearPack")
            self.assertFalse(page.is_visible("#saveVoices"))
            page.click("#syncVoices")
            page.wait_for_function("recordings.size === 2")
            self.assertFalse(page.is_visible("#generateVoices"))
            self.assertEqual(self.record.call_count, 1)
            self.assertEqual(errors, [])
            browser.close()
