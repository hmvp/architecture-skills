"""Tests of the change-coupling skill's `cochange.py`, on a history built for the purpose."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[3] / "skills/change-coupling-review/scripts/cochange.py"

ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "Ada",
    "GIT_AUTHOR_EMAIL": "ada@example.org",
    "GIT_COMMITTER_NAME": "Ada",
    "GIT_COMMITTER_EMAIL": "ada@example.org",
}


class Repo:
    def __init__(self, directory: str):
        self.dir = Path(directory)
        self.git("init", "-q", "-b", "main")
        self.tick = 0

    def git(self, *args: str, env: dict | None = None) -> None:
        subprocess.run(["git", "-C", str(self.dir), *args], check=True, env=env or ENV, capture_output=True)

    def commit(self, subject: str, *paths: str, author: str | None = None) -> None:
        """Change every path named (create it when new) and commit."""
        self.tick += 1
        for path in paths:
            target = self.dir / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "a", encoding="utf-8") as handle:
                handle.write(f"{subject} {self.tick}\n" * 3)
        self.git("add", "-A")
        env = {**ENV, "GIT_AUTHOR_EMAIL": author} if author else ENV
        date = f"2026-01-{self.tick:02d}T12:00:00"
        self.git("commit", "-q", "-m", subject, env={**env, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date})


def build(directory: str) -> Repo:
    repo = Repo(directory)
    # A sweep that touches more files than --max-files allows.
    repo.commit("Add everything", "api/x.py", "store/y.py", "store/Cargo.lock", *[f"bulk/f{n}.py" for n in range(40)])
    (repo.dir / "store/image.bin").write_bytes(b"\x00\x01\x02\x00")
    repo.commit("First shared change", "api/x.py", "store/y.py", "store/Cargo.lock")
    repo.commit("Second shared change", "api/x.py", "store/y.py")
    repo.commit("Third shared change", "api/x.py", "store/y.py", "store/image.bin")
    repo.git("mv", "store/y.py", "store/z.py")
    repo.commit("Rename y to z")
    repo.commit("Fourth shared change", "api/x.py", "store/z.py")
    repo.commit("Fifth shared change", "api/x.py", "store/z.py")
    repo.commit("api alone", "api/x.py")
    repo.commit("Bump the base image", "api/x.py", "store/z.py", author="renovate[bot]@example.org")
    for n in range(5):
        repo.commit(f"Dockerfiles {n}", "one/Dockerfile", "two/Dockerfile", "three/Dockerfile")
    return repo


def run(repo: Repo, *args: str) -> str:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *args, "--repo", str(repo.dir)],
        check=True, capture_output=True, text=True, env=ENV,
    )
    return result.stdout


class CochangeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = build(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def mine(self, *args: str) -> dict:
        out = Path(self.tmp.name) / "out.json"
        try:
            run(self.repo, "mine", "--json", str(out), *args)
            return json.loads(out.read_text())
        finally:
            out.unlink(missing_ok=True)

    def pair(self, result: dict, a: str, b: str) -> dict:
        rows = [row for row in result["file_pairs"] if {row["a"], row["b"]} == {a, b}]
        self.assertEqual(len(rows), 1, f"expected one row for {a} and {b}")
        return rows[0]

    def test_a_renamed_file_keeps_its_history(self):
        row = self.pair(self.mine(), "api/x.py", "store/z.py")
        self.assertEqual(row["shared"], 6)
        self.assertTrue(row["across"])
        # z.py has the rename as a seventh commit; x.py has one commit of its own.
        self.assertEqual((row["a_revs"], row["b_revs"]), (7, 7))
        self.assertEqual(row["degree"], 86)

    def test_the_side_with_fewer_commits_comes_first(self):
        row = self.pair(self.mine("--skip-subject", "^Rename"), "api/x.py", "store/z.py")
        self.assertEqual((row["a"], row["a_revs"], row["b_revs"]), ("store/z.py", 6, 7))
        self.assertEqual((row["a_with_b"], row["b_with_a"]), (100, 86))

    def test_large_commits_lock_files_and_binaries_are_left_out(self):
        result = self.mine()
        history = result["history"]
        self.assertEqual(history["commits_over_max_files"], 1)
        self.assertEqual(history["largest_skipped"][0]["subject"], "Add everything")
        counted = {row["file"] for row in result["files"]}
        self.assertNotIn("store/Cargo.lock", counted)
        self.assertNotIn("store/image.bin", counted)
        self.assertNotIn("bulk/f0.py", counted)

    def test_bot_commits_are_reported_and_can_be_skipped(self):
        self.assertEqual(self.mine()["history"]["commits_by_bots"], 1)
        result = self.mine("--skip-author", "*renovate*")
        self.assertEqual(result["history"]["commits_skipped_as_asked"], 1)
        self.assertEqual(self.pair(result, "api/x.py", "store/z.py")["shared"], 5)

    def test_three_files_that_change_together_are_one_cluster(self):
        result = self.mine()
        self.assertEqual(len(result["file_clusters"]), 1)
        cluster = result["file_clusters"][0]
        self.assertEqual(cluster["members"], ["one/Dockerfile", "three/Dockerfile", "two/Dockerfile"])
        self.assertEqual(cluster["weakest"], 100)
        self.assertEqual(len(result["group_clusters"]), 1)
        report = run(self.repo, "mine")
        self.assertIn("3 pairs inside the clusters above are not repeated", report)

    def test_groups_follow_depth_and_a_groups_file(self):
        alone = {row["group"]: row for row in self.mine()["groups"]}
        self.assertEqual((alone["api"]["revs"], alone["api"]["alone"]), (7, 1))
        rules = Path(self.tmp.name) / "groups.txt"
        rules.write_text("# one module in two directories\napi backend\nstore/*.py backend\n")
        try:
            result = self.mine("--groups", str(rules))
        finally:
            rules.unlink()
        self.assertFalse(self.pair(result, "api/x.py", "store/z.py")["across"])
        backend = {row["group"]: row for row in result["groups"]}["backend"]
        self.assertEqual(backend["alone_share"], 100)

    def test_commits_lists_what_two_sides_share(self):
        out = run(self.repo, "commits", "api", "store/z.py")
        self.assertTrue(out.startswith("6 kept commits touch api and store/z.py"))
        self.assertIn("Third shared change", out)
        self.assertNotIn("api alone", out)
        alone = run(self.repo, "commits", "api/x.py")
        self.assertTrue(alone.startswith("7 kept commits touch api/x.py"))
        self.assertIn("with: store (1)", alone)

    def test_commits_takes_its_filters_from_a_run(self):
        out = Path(self.tmp.name) / "run.json"
        try:
            run(self.repo, "mine", "--json", str(out), "--skip-author", "*renovate*", "--depth", "1")
            listed = subprocess.run(
                [sys.executable, str(SCRIPT), "commits", "--from", str(out), "api", "store"],
                check=True, capture_output=True, text=True, env=ENV, cwd="/",
            ).stdout
        finally:
            out.unlink(missing_ok=True)
        self.assertTrue(listed.startswith("5 kept commits touch api and store"))
        self.assertNotIn("Bump the base image", listed)

    def test_commits_gives_the_name_a_file_had_then(self):
        out = run(self.repo, "commits", "api/x.py", "store/z.py")
        first = out.index("First shared change")
        self.assertIn("named then: store/y.py (now store/z.py)", out[first:])
        self.assertNotIn("named then", out[: out.index("Fourth shared change") + 30])

    def test_commits_of_one_issue_count_as_one_change(self):
        result = self.mine("--issue", r"Dockerfiles")
        self.assertEqual(result["history"]["commits_joined_by_issue"], 4)
        self.assertEqual(result["file_clusters"], [])
        self.assertEqual({row["file"]: row["revs"] for row in result["files"]}["one/Dockerfile"], 1)

    def test_dates_recent_counts_and_what_was_skipped(self):
        result = self.mine("--skip-subject", "^Rename")
        history = result["history"]
        self.assertEqual((history["from"], history["to"]), ("2026-01-02", "2026-01-14"))
        self.assertEqual([entry["subject"] for entry in history["skipped_as_asked"]], ["Rename y to z"])
        row = self.pair(result, "api/x.py", "store/z.py")
        self.assertEqual((row["last"], row["recent"]), ("2026-01-09", 0))
        cluster = result["file_clusters"][0]
        self.assertEqual((cluster["last"], cluster["recent"], cluster["most_shared"]), ("2026-01-14", 4, 5))
        self.assertEqual(result["carriers"][0]["pairs"], 3)

    def test_a_file_that_says_it_is_generated_is_marked(self):
        (self.repo.dir / "api/schema.py").write_text("# Generated by the schema tool. DO NOT EDIT.\n")
        try:
            self.repo.git("add", "-A")
            self.repo.commit("Schema", "api/x.py")
            kinds = {row["file"]: row["kind"] for row in self.mine()["files"]}
            self.assertEqual(kinds["api/schema.py"], "generated")
        finally:
            self.repo.git("reset", "-q", "--hard", "HEAD~1")
            self.repo.tick -= 1

    def test_a_path_limits_the_history(self):
        result = self.mine("api")
        self.assertEqual({row["file"] for row in result["files"]}, {"api/x.py"})
        self.assertEqual(result["file_pairs"], [])

    def test_a_path_keeps_the_commits_from_before_a_file_moved_into_it(self):
        self.repo.git("mv", "store", "depot")
        self.repo.commit("Move the store")
        try:
            result = self.mine("depot")
            revs = {row["file"]: row["revs"] for row in result["files"]}
        finally:
            self.repo.git("reset", "-q", "--hard", "HEAD~1")
            self.repo.tick -= 1
        # The move, the seven commits as store/y.py and store/z.py, and the first commit:
        # seen through the path it touches one counted file, so it is no sweep.
        self.assertEqual(revs["depot/z.py"], 9)

    def test_rows_lists_each_row_with_the_subjects_of_its_commits(self):
        out = Path(self.tmp.name) / "rows.json"
        try:
            run(self.repo, "mine", "--json", str(out), "--depth", "1")
            listed = subprocess.run(
                [sys.executable, str(SCRIPT), "rows", "--from", str(out)],
                check=True, capture_output=True, text=True, env=ENV, cwd="/",
            ).stdout
            newest = subprocess.run(
                [sys.executable, str(SCRIPT), "commits", "--from", str(out), "--limit", "1", "api", "store"],
                check=True, capture_output=True, text=True, env=ENV, cwd="/",
            ).stdout
        finally:
            out.unlink(missing_ok=True)
        cluster = listed[listed.index("## File clusters"):listed.index("## Group pairs")]
        self.assertIn("cluster of 3", cluster)
        self.assertIn("touches 3  Dockerfiles 4", cluster)
        pairs = listed[listed.index("## File pairs across groups"):listed.index("## Hotspots")]
        self.assertIn("P1  api/x.py (7)  ~  store/z.py (7)", pairs)
        self.assertIn("shared 6, recent 0, degree 86%", pairs)
        self.assertIn("Fifth shared change", pairs)
        self.assertNotIn("api alone", pairs)
        self.assertIn("H1  ", listed[listed.index("## Hotspots"):])
        self.assertTrue(newest.startswith("6 kept commits touch api and store; the newest 1 are listed"))
        self.assertIn("Bump the base image", newest)
        self.assertNotIn("Fifth shared change", newest)


if __name__ == "__main__":
    unittest.main()
