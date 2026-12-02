"""Tests for the dev-journal scripts. Standard library only.

Run from the repository root:  python3 -m unittest discover tests
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "dev-journal"
COLLECT = SKILL / "scripts" / "collect_sessions.py"
CONFIG = SKILL / "scripts" / "journal_config.py"
DEMO = SKILL / "examples" / "demo"
DEMO_CWD = "/Users/demo/code/invoice-api"
DEMO_DATE = "2026-11-30"


def run(script: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    full_env = {k: v for k, v in os.environ.items()
                if k not in ("CLAUDE_CONFIG_DIR", "DEV_JOURNAL_CONFIG")}
    full_env.update(env or {})
    return subprocess.run([sys.executable, str(script), *args],
                          capture_output=True, text=True, env=full_env)


class CollectSessionsTest(unittest.TestCase):
    def setUp(self) -> None:
        # Copy the demo so the mtime pre-filter sees fresh files, whatever the
        # checkout date.
        self.tmp = Path(tempfile.mkdtemp())
        self.config_dir = self.tmp / "claude-config"
        shutil.copytree(DEMO / "claude-config", self.config_dir)
        now = time.time()
        for f in self.config_dir.rglob("*.jsonl"):
            os.utime(f, (now, now))
        self.env = {"TZ": "UTC", "HOME": "/Users/demo", "CLAUDE_CONFIG_DIR": str(self.config_dir)}

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def collect(self, *args: str) -> subprocess.CompletedProcess:
        return run(COLLECT, "--cwd", DEMO_CWD, *args, env=self.env)

    def test_digest_matches_expected(self) -> None:
        result = self.collect("--date", DEMO_DATE)
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = (DEMO / "expected" / "digest.md").read_text(encoding="utf-8")
        self.assertEqual(result.stdout, expected)

    def test_drops_what_a_journal_does_not_need(self) -> None:
        out = self.collect("--date", DEMO_DATE).stdout
        self.assertNotIn("Injected harness text", out)
        self.assertNotIn("system-reminder", out)
        self.assertNotIn("RAW TOOL OUTPUT", out)
        self.assertNotIn("subagent's notes", out)
        self.assertNotIn("day before", out)

    def test_no_home_or_absolute_project_paths(self) -> None:
        out = self.collect("--date", DEMO_DATE).stdout
        self.assertNotIn("/Users/demo", out)
        self.assertIn("src/invoice/totals.py", out)

    def test_single_session(self) -> None:
        out = self.collect("--date", DEMO_DATE, "--session", "8f1c2a90-demo-0002").stdout
        self.assertIn("Cache exchange rates", out)
        self.assertNotIn("Fix flaky invoice total test", out)

    def test_all_projects(self) -> None:
        result = run(COLLECT, "--cwd", "/somewhere/else", "--all-projects", "--date", DEMO_DATE, env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Sessions: 2", result.stdout)

    def test_no_activity_exits_3(self) -> None:
        self.assertEqual(self.collect("--date", "2026-11-28").returncode, 3)

    def test_unknown_folder_exits_2(self) -> None:
        result = run(COLLECT, "--cwd", "/somewhere/else", "--date", DEMO_DATE, env=self.env)
        self.assertEqual(result.returncode, 2)


class JournalConfigTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.path = self.tmp / "config.json"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def load(self, data: dict | str | None = None) -> dict:
        if data is not None:
            self.path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        result = run(CONFIG, env={"DEV_JOURNAL_CONFIG": str(self.path), "HOME": str(self.tmp)})
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_missing_file_gives_defaults(self) -> None:
        cfg = self.load()
        self.assertFalse(cfg["_exists"])
        self.assertEqual(cfg["_path"], str(self.path))
        self.assertEqual(cfg["destination"], "chat")
        self.assertEqual(len(cfg["retro_questions"]), 5)

    def test_user_values_merge_over_defaults(self) -> None:
        cfg = self.load({"destination": "file", "file": {"path": "~/journal/"}, "language": "it"})
        self.assertTrue(cfg["_exists"])
        self.assertEqual(cfg["destination"], "file")
        self.assertEqual(cfg["file"]["path"], f"{self.tmp}/journal/")
        self.assertEqual(cfg["language"], "it")
        self.assertIn("data_source_id", cfg["notion"])
        self.assertEqual(cfg["_warnings"], [])

    def test_bad_destination_falls_back_to_chat(self) -> None:
        cfg = self.load({"destination": "email"})
        self.assertEqual(cfg["destination"], "chat")
        self.assertEqual(len(cfg["_warnings"]), 1)

    def test_missing_profile_file_is_reported(self) -> None:
        present = self.tmp / "profile.md"
        present.write_text("# profile\n", encoding="utf-8")
        cfg = self.load({"content": {"profile_files": [str(present), "~/missing.md"]}})
        self.assertEqual(cfg["content"]["profile_files"], [str(present), f"{self.tmp}/missing.md"])
        self.assertEqual(len(cfg["_warnings"]), 1)
        self.assertIn("missing.md", cfg["_warnings"][0])

    def test_old_content_repo_key_is_reported(self) -> None:
        cfg = self.load({"content_repo": "~/content"})
        self.assertTrue(any("content_repo" in w for w in cfg["_warnings"]))

    def test_invalid_json_exits_1(self) -> None:
        self.path.write_text("{not json", encoding="utf-8")
        result = run(CONFIG, env={"DEV_JOURNAL_CONFIG": str(self.path)})
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
