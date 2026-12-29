"""Tests of the decision-recovery skill's `origin.py`, on a history built for the purpose."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[3] / "skills/decision-recovery/scripts/origin.py"

ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "Ada",
    "GIT_AUTHOR_EMAIL": "ada@example.org",
    "GIT_COMMITTER_NAME": "Ada",
    "GIT_COMMITTER_EMAIL": "ada@example.org",
}


class OriginTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = Path(cls.tmp.name)
        cls.tick = 0
        cls.git("init", "-q", "-b", "main")
        cls.write("store.py", "import sqlite3\n\nTIMEOUT = 5\n\ndef save():\n    pass\n")
        cls.write("legacy_cache.py", "CACHE = {}\n")
        cls.commit("Add the store")
        cls.write("store.py", "import sqlite3\n\nTIMEOUT = 30\n\ndef save():\n    pass\n")
        cls.write("docs/adr/0001-timeout.md", "# Thirty seconds\n")
        cls.commit(
            "Wait thirty seconds for the store (SHOP-12)",
            "The backup job holds the lock for up to twenty seconds, see #7.\n\nCo-authored-by: Bob <bob@example.org>",
        )
        (cls.repo / "legacy_cache.py").unlink()
        cls.commit("Drop the cache", "It served stale prices after a restart.")
        cls.write("store.py", "import sqlite3\n\n\nTIMEOUT = 30\n\n\ndef save():\n    return None\n")
        cls.commit("Format")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def git(cls, *args: str, env: dict | None = None) -> None:
        subprocess.run(["git", "-C", str(cls.repo), *args], check=True, env=env or ENV, capture_output=True)

    @classmethod
    def write(cls, name: str, text: str) -> None:
        path = cls.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    @classmethod
    def commit(cls, subject: str, body: str = "") -> None:
        cls.tick += 1
        date = f"2026-02-{cls.tick:02d}T12:00:00"
        cls.git("add", "-A")
        cls.git("commit", "-q", "-m", subject, *(["-m", body] if body else []),
                env={**ENV, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date})

    def run_script(self, *args: str) -> str:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--repo", str(self.repo), *args],  # options first, then the command
            check=True, capture_output=True, text=True, env=ENV,
        ).stdout

    def test_lines_lists_every_commit_oldest_first_with_its_message(self):
        out = self.run_script("lines", "store.py:4")
        # The commit that only moved the line down is not among them.
        self.assertTrue(out.startswith("2 commits changed store.py:4-4, oldest first"))
        self.assertNotIn("Format", out)
        self.assertLess(out.index("Add the store"), out.index("Wait thirty seconds"))
        # Each commit shows what it put on the line, so that a reader sees which one wrote this text.
        self.assertLess(out.index("wrote: TIMEOUT = 5"), out.index("wrote: TIMEOUT = 30"))
        self.assertIn("Ada with Bob", out)
        self.assertNotIn("is not listed above", out)
        self.assertIn("| The backup job holds the lock for up to twenty seconds, see #7.", out)
        self.assertIn("names: #7 SHOP-12", out)
        self.assertNotIn("Co-authored-by", out)
        self.assertIn("documents in the same commit: docs/adr/0001-timeout.md", out)

    def test_text_says_how_the_number_of_occurrences_changed(self):
        out = self.run_script("text", "TIMEOUT = 30")
        self.assertTrue(out.startswith("1 commits changed how often 'TIMEOUT = 30' occurs"))
        self.assertIn("(0 -> 1 occurrences)", out)
        gone = self.run_script("text", "TIMEOUT = 5")
        self.assertIn("(0 -> 1 occurrences)", gone)
        self.assertIn("(1 -> 0 occurrences)", gone)

    def test_regex_finds_an_edit_that_keeps_the_name(self):
        # `TIMEOUT` occurs once before and after the change from 5 to 30: only --regex sees that commit.
        self.assertTrue(self.run_script("text", "TIMEOUT").startswith("1 commits changed how often"))
        out = self.run_script("text", "--regex", "TIMEOUT = [0-9]+")
        self.assertTrue(out.startswith("2 commits added or removed a line matching"))
        self.assertIn("None: the string may have been edited in place", self.run_script("text", "no such text"))

    def test_profile_says_what_the_history_can_give(self):
        out = self.run_script("profile")
        self.assertTrue(out.startswith("4 commits, 2026-02-01 to 2026-02-04, 1 authors; 0 are merges."))
        self.assertIn("a message beyond the subject (40 characters or more): 1 of 4 (25%)", out)
        self.assertIn("names an issue, a pull request or a link: 1 of 4 (25%)", out)
        self.assertIn("documents that record decisions by their name or place: 1\n    docs/adr/0001-timeout.md", out)
        self.assertIn("names a co-author: 1 of 4 (25%)", out)
        self.assertIn("NOTE: most commits say what changed in a subject only", out)
        self.assertNotIn("CAUTION", out)

    def test_message_finds_words_that_are_in_no_file(self):
        out = self.run_script("message", "stale prices")
        self.assertTrue(out.startswith("1 commits have 'stale prices' in their message"))
        self.assertIn("Drop the cache", out)

    def test_brief_gives_the_subject_only(self):
        out = self.run_script("--brief", "text", "TIMEOUT = 30")
        self.assertIn("Wait thirty seconds for the store (SHOP-12)", out)
        self.assertNotIn("| The backup job", out)

    def test_lines_can_start_from_an_earlier_commit(self):
        out = self.run_script("lines", "--at", "HEAD~1", "store.py:3")
        self.assertTrue(out.startswith("2 commits changed store.py:3-3 as of HEAD~1, oldest first"))

    def test_removed_finds_the_commit_that_deleted_a_file(self):
        out = self.run_script("removed", "*cache*")
        self.assertTrue(out.startswith("1 commits deleted a file matching *cache*"))
        self.assertIn("(deleted legacy_cache.py)", out)
        self.assertIn("| It served stale prices after a restart.", out)

    def test_commit_shows_one_commit_and_says_when_it_has_no_message(self):
        out = self.run_script("commit", "HEAD")
        self.assertIn("Format", out)
        self.assertIn("(no message beyond the subject)", out)


if __name__ == "__main__":
    unittest.main()
