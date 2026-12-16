import unittest

import audience


class AudienceTests(unittest.TestCase):
    def test_level_spellings(self):
        for text in ("Level 4", "level Four", "NTA 4", "L4"):
            with self.subTest(text=text):
                self.assertEqual([m.value for m in audience.find_mentions(text)], ["level:L4"])
        self.assertEqual([m.value for m in audience.find_mentions("Level Seven Two")], ["level:L7-2"])
        self.assertEqual([m.value for m in audience.find_mentions("Level 4 and 5")], ["level:MULTI"])

    def test_conflicts_are_withheld(self):
        sentence = audience.Sentence("ICT students", False)
        result = audience._pick([("ICT", 0.92, sentence), ("BUS", 0.45, sentence)],
                                audience.DEFAULT_THRESHOLDS, "Choose manually")
        self.assertIsNone(result["value"])
        self.assertEqual(result["note"], "Choose manually")

    def test_category_and_matching_level_can_coexist(self):
        sentence = audience.Sentence("Diploma Level 4 students", False)
        result = audience._pick([("category:DIPLOMA", 0.95, sentence), ("level:L4", 0.85, sentence)],
                                audience.DEFAULT_THRESHOLDS, "Choose manually", audience._consistent,
                                lambda value: int(value.startswith("level:")))
        self.assertEqual(result["value"], "level:L4")
        self.assertIn("Level 4", result["evidence"])

    def test_uncertain_level_is_withheld(self):
        sentence = audience.Sentence("Level 7 students", False)
        result = audience._pick([("level:L7?", 0.99, sentence)], audience.DEFAULT_THRESHOLDS, "Choose manually")
        self.assertIsNone(result["value"])


if __name__ == "__main__":
    unittest.main()
