"""Build voice packs in a temporary directory with no network access or paid calls."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import narrate


class NarrationTests(unittest.TestCase):
    def test_both_routes_and_legacy_dialogue(self):
        tsv = ("\ufeffTitle\r\nA\tB\t@branch\tWhy\tX\tY\tboth\tTest\tResult\t=\t=\tEnd"
               "\t\tSecond\tFirst\r\nC\tD\tQuestion\tAnswer")
        self.assertEqual(list(narrate.lines(tsv)), [
            (2, "Why"), (1, "X"), (2, "Y"),
            (2, "Test"), (1, "Result"), (1, "Test"), (2, "Result"),
            (1, "End"), (2, "End"), (2, "B"), (2, "A"), (2, "Second"), (1, "First"),
            (2, "D"), (2, "C"), (1, "Question"), (2, "Answer"),
        ])
        self.assertEqual(narrate.narration_text("___x2__y___."), "blank x2 blank y blank.")

    @patch("builtins.print")
    @patch.object(narrate, "record")
    def test_dry_run_budget_and_cached_rebuild(self, record, _print):
        record.return_value = {"audio": "AAAA", "starts": [0]}
        with tempfile.TemporaryDirectory() as tmp, patch.object(narrate, "OUT", Path(tmp)):
            lesson = Path(tmp) / "demo.tsv"
            lesson.write_text("Title\nA\tB\nC\tB", encoding="utf8")

            def run(*args):
                with patch("sys.argv", ["narrate.py", str(lesson), *args]):
                    narrate.main()

            run()
            with self.assertRaisesRegex(SystemExit, "Over budget"):
                run("--generate", "2")
            record.assert_not_called()
            run("--generate", "3")
            self.assertEqual(record.call_count, 3)
            record.reset_mock()
            run("--generate", "0")
            record.assert_not_called()
            pack = json.loads(lesson.with_suffix(".voices.json").read_text())
            self.assertEqual([c["text"] for c in pack], ["B", "A", "C"])
            self.assertIn(json.dumps(pack), lesson.with_suffix(".html").read_text(encoding="utf8"))
