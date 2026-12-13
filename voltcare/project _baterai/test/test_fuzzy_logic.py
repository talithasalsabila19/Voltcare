import unittest

from fuzzy_logic import analyze_battery, validate_input


class BatteryFuzzyLogicTests(unittest.TestCase):
    def test_good_condition_should_be_low(self):
        result = analyze_battery(25, 0.5, 20, 100)
        self.assertEqual(result["category"], "Rendah")
        self.assertGreaterEqual(result["output_value"], 0)
        self.assertLessEqual(result["output_value"], 40)

    def test_medium_condition_should_be_medium(self):
        result = analyze_battery(33, 2, 55, 600)
        self.assertEqual(result["category"], "Sedang")
        self.assertGreater(result["output_value"], 40)
        self.assertLessEqual(result["output_value"], 70)

    def test_bad_condition_should_be_high(self):
        result = analyze_battery(45, 4, 90, 1300)
        self.assertEqual(result["category"], "Tinggi")
        self.assertGreater(result["output_value"], 70)
        self.assertLessEqual(result["output_value"], 100)

    def test_input_out_of_range_should_fail_validation(self):
        error = validate_input(51, 2, 50, 500)
        self.assertIn("20-50", error)


if __name__ == "__main__":
    unittest.main()
