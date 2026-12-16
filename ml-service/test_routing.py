import unittest

import audience
import routing


class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = audience.load_model()

    def test_clear_restrictions_and_all_students(self):
        result = routing.route(self.model, "Hostel briefing",
                               "All Level Four ICT students staying in the college hostels should attend the briefing.")
        self.assertTrue(result["ready"])
        self.assertEqual(result["audience"], {"department": "ICT", "studyTarget": "level:L4", "residence": "HOSTEL"})
        result = routing.route(self.model, "Assembly", "All students are invited to the assembly.")
        self.assertTrue(result["ready"])
        self.assertTrue(result["allStudents"])

    def test_unclear_excluded_and_alternative_audiences_remain_drafts(self):
        for title, body in [
            ("Meeting", "The hall is closed tomorrow."),
            ("Meeting", "ICT or Business students should attend."),
            ("Meeting", "All students except Level 4 students should attend."),
            ("Meeting", "All students who failed the examination should attend."),
            ("Meeting", "ICT students with missing coursework should attend."),
            ("Wi-Fi maintenance in the ICT lab", "The ICT lab Wi-Fi will be offline tomorrow. All students should use the library network."),
        ]:
            with self.subTest(body=body):
                self.assertFalse(routing.route(self.model, title, body)["ready"])

    def test_explicit_female_audience(self):
        result = routing.route(self.model, "Gender meeting", "Female students are invited to the meeting.")
        self.assertTrue(result["ready"])
        self.assertEqual(result["audience"].get("gender"), "FEMALE")


if __name__ == "__main__":
    unittest.main()
