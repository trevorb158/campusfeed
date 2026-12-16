import json
import unittest
from pathlib import Path
from model import HEADS, predict, predict_loan, tokens


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = json.loads(Path(__file__).with_name("model.json").read_text())

    def test_level_aliases(self):
        self.assertEqual(tokens("Level Four"), tokens("level 4"))
        self.assertEqual(tokens("NTA 4"), tokens("Level 4"))
        self.assertEqual(tokens("Level seven one"), tokens("L7-1"))

    def test_unknown_text_abstains(self):
        result = predict(self.model, "zxqvplm")
        self.assertTrue(all(field["value"] is None for field in result.values()))

    def test_outputs_use_known_labels(self):
        for text in ["ICT Level 4 hostel residents", "Business diploma students outside the hostel",
                     "All students check the examination timetable"]:
            for head, prediction in predict(self.model, text).items():
                self.assertIn(prediction["value"], [None] + HEADS[head])
                self.assertTrue(0 <= prediction["confidence"] <= 1)

    def test_example_target(self):
        result = predict(self.model, "Level Four ICT hostel residents")
        self.assertEqual(result["department"]["value"], "ICT")
        self.assertEqual(result["studyTarget"]["value"], "level:L4")
        self.assertEqual(result["residence"]["value"], "HOSTEL")

    def test_notices_without_a_target_get_no_invented_audience(self):
        loan_model = json.loads(Path(__file__).with_name("loan-model.json").read_text())
        for text in ["Health and wellness seminar. Female students are invited to the wellness seminar in the main hall.",
                     "Welcome back. Welcome back to campus. We wish you a productive semester.",
                     "Dissertation proposal deadline. Degree students must submit their dissertation proposals by Friday."]:
            result = predict(self.model, text)
            self.assertIsNone(result["residence"]["value"], text)
            self.assertIsNone(result["department"]["value"], text)
            self.assertIsNone(predict_loan(loan_model, text)["value"], text)

class LoanModelTests(unittest.TestCase):
    def test_loan_audiences(self):
        from model import predict_loan
        model = json.loads(Path(__file__).with_name("loan-model.json").read_text())
        for text, label in [
            ("HESLB loan recipients attend the funding briefing", "HESLB"),
            ("Privately funded students attend the fees meeting", "PRIVATE"),
            ("Government sponsored students should check office hours", "GOVERNMENT_SPONSORED"),
            ("All ICT students attend the lab briefing", None),
        ]:
            self.assertEqual(predict_loan(model, text)["value"], label)


if __name__ == "__main__":
    unittest.main()
