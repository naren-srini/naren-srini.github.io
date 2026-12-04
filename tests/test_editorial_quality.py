"""Focused editorial regressions and factual/quotation preservation.

These checks support, but cannot replace, human-style editorial review.
"""
import copy
import hashlib
import json
import re
import unittest
from pathlib import Path

from test_editorial_copy import pages

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/editorial-invariants.json"


def protected(path, value):
    value = copy.deepcopy(value)
    if path.endswith("/profile.json"):
        for key in ["about", "focus", "background"]:
            value.pop(key)
        for record in value["education"]:
            record.pop("description")
        for record in value["awards"]:
            record.pop("description")
    elif path.endswith("/experience.json"):
        for record in value:
            for key in ["summary", "paragraphs", "bullets"]:
                record.pop(key)
    else:
        for record in value["projects"]:
            for key in ["summary", "paragraphs"]:
                record.pop(key)
        for record in value["volunteering"]:
            record.pop("paragraphs")
    return value


class EditorialQualityTests(unittest.TestCase):
    def test_protected_facts_quotes_and_original_abstracts_are_unchanged(self):
        expected = json.loads(FIXTURE.read_text())
        for path, digest in expected["protected_sha256"].items():
            with self.subTest(path=path):
                value = json.loads((ROOT / path).read_text())
                actual = hashlib.sha256(json.dumps(protected(path, value), sort_keys=True, ensure_ascii=False).encode()).hexdigest()
                self.assertEqual(actual, digest, "Only approved authorial prose may change")
        experience = json.loads((ROOT / "src/data/experience.json").read_text())
        for record in experience:
            self.assertEqual([len(record["paragraphs"]), len(record["bullets"])], expected["role_shapes"][record["id"]])
            prose = " ".join([record["summary"], *record["paragraphs"], *record["bullets"]])
            for metric in expected["protected_metrics"].get(record["id"], []):
                self.assertIn(metric, prose)
        archive = json.loads((ROOT / "src/data/portfolio-archive.json").read_text())
        for key, records in expected["archive_shapes"].items():
            for record in archive[key]:
                self.assertEqual(len(record["paragraphs"]), records[record["id"]])
        lakes = next(record for record in archive["projects"] if record["id"] == "mitigating-harmful-algae-bloom-in-the-great-lakes")
        for figure in ["nearly 56 million", "nearly 12 million"]:
            self.assertIn(figure, " ".join(lakes["paragraphs"]))

    def test_known_authorial_grammar_regressions_do_not_recur(self):
        # Exact defects found in authorial prose, not generic grammar heuristics
        # that could silently rewrite a colleague's quotation or paper abstract.
        patterns = [
            r"\bas a AI beta tester\b",
            r"\btechnical guidance and help team\b",
            r"\bScope the capstone project\b",
            r"\bNetwork-based security is a becoming\b",
            r"\bOur proposal encompass\b",
            r"\bcan use it make\b",
            r"\bassistants sound robotic more natural\b",
            r"\bIn addition, operated as a liaison\b",
            r"\ba signal which are all\b",
            r"\binto to power system\b",
            r"\bAlways exploring new frontiers, whether\b",
            r"\bassess evaluation performance results\b",
        ]
        findings = []
        for route, parsed in pages().items():
            text = " ".join(" ".join(parsed.copy).split())
            for pattern in patterns:
                if re.search(pattern, text):
                    findings.append({"route": route, "pattern": pattern})
        self.assertEqual(findings, [], json.dumps(findings, indent=2))


if __name__ == "__main__":
    unittest.main()
