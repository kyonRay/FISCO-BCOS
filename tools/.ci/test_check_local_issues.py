import unittest
from pathlib import Path

from check_local_issues import is_ticket, validate


class LocalIssuesTest(unittest.TestCase):
    path = Path(".scratch/example/issues/01-task.md")

    def test_ticket_scope(self):
        self.assertTrue(is_ticket(self.path))
        for path in ("issues/01-task.md", ".scratch/example/issues/README.md",
                     ".scratch/example/evidence/issues/01-task.md"):
            self.assertFalse(is_ticket(path))

    def test_triage_with_free_form_progress(self):
        self.assertEqual(validate(self.path, "Status: 已合入\nTriage: ready-for-agent\n", new=True), [])
        self.assertEqual(validate(self.path, "Status: needs-info\n", new=True), [])
        self.assertTrue(validate(self.path, "Status: need-info\n", new=True))
        self.assertTrue(validate(self.path, "Triage: need-info\n"))

    def test_legacy_id_and_metadata(self):
        legacy = self.path.with_name("E1-legacy.md")
        self.assertEqual(validate(legacy, "Status: 已合入\n"), [])
        self.assertTrue(validate(legacy, "Status: needs-info\n", new=True))
        self.assertTrue(validate(self.path.with_name("00-task.md"), "Status: needs-info\n", new=True))

    def test_wayfinder_state_is_separate_from_triage(self):
        self.assertEqual(validate(self.path, "Type: research\nStatus: open\n", new=True), [])
        self.assertTrue(validate(self.path, "Type: research\nStatus: ready-for-agent\n", new=True))
        self.assertTrue(validate(self.path, "Type: unknown\nStatus: open\n", new=True))

    def test_only_top_level_metadata_is_checked(self):
        text = "Triage: needs-info\n```text\nTriage: ignored\n```\n## Comments\nTriage: history\n"
        self.assertEqual(validate(self.path, text, new=True), [])
        self.assertTrue(validate(self.path, "Triage: needs-info\nTriage: wontfix\n"))


if __name__ == "__main__":
    unittest.main()
