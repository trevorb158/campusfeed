import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("export_ai_evaluation", Path(__file__).with_name("export-ai-evaluation.py"))
export = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export)


class ExportTests(unittest.TestCase):
    def test_summary_only_contains_aggregate_metrics(self):
        counts = {key: 1 for key in export.COUNTS}
        fields = {field: dict(counts, evidence="private notice") for field in export.FIELDS}
        report = {
            f"{engine}/{dataset}": {
                "notices": 2, "exact": 1, "harmful": 0, "fields": fields,
                "details": [{"title": "private notice"}],
            }
            for engine in export.ENGINES for dataset in export.SETS
        }
        model = {"version": 2, "training": {"notices": 10, "seed": 1, "epochs": 2}}
        summary = export.summarize(report, model)
        self.assertEqual(len(summary["results"]), 6)
        for result in summary["results"].values():
            self.assertEqual(set(result), {"notices", "exact", "harmful", "fields"})
            for field in result["fields"].values():
                self.assertEqual(set(field), set(export.COUNTS))


if __name__ == "__main__":
    unittest.main()
