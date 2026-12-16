import copy
import json
import stat
import tempfile
import unittest
from pathlib import Path

import audience
import evaluate_reviewed as reviewed


class ReviewedEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "schemaVersion": 1,
            "attestations": {"permissionToUse": True, "deidentified": True, "labelsReviewed": True},
            "notices": [{"title": "Example assembly", "body": "All students are invited to the assembly.",
                         "audience": dict.fromkeys(reviewed.FIELDS)}],
        }

    def test_requires_review_and_complete_labels(self):
        data = copy.deepcopy(self.data)
        data["attestations"]["labelsReviewed"] = False
        with self.assertRaises(ValueError):
            reviewed.validate(data)
        data = copy.deepcopy(self.data)
        del data["notices"][0]["audience"]["gender"]
        with self.assertRaises(ValueError):
            reviewed.validate(data)

    def test_rejects_invalid_values_and_duplicates(self):
        data = copy.deepcopy(self.data)
        data["notices"][0]["audience"]["department"] = "UNKNOWN"
        with self.assertRaises(ValueError):
            reviewed.validate(data)
        data = copy.deepcopy(self.data)
        data["notices"].append(copy.deepcopy(data["notices"][0]))
        with self.assertRaises(ValueError):
            reviewed.validate(data)

    def test_summary_contains_only_metrics_and_private_file_permissions(self):
        notices = reviewed.validate(self.data)
        summary = reviewed.summarize(audience.load_model(), notices)
        self.assertEqual(summary["notices"], 1)
        self.assertEqual(summary["routing"]["exact"], 1)
        self.assertNotIn("Example assembly", json.dumps(summary))
        self.assertNotIn("All students", json.dumps(summary))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.json"
            reviewed.write_private(path, summary)
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(json.loads(path.read_text()), summary)


if __name__ == "__main__":
    unittest.main()
