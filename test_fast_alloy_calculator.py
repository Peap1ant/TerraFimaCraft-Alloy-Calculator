import unittest

from main import AlloyCalculator, FastAlloyCalculator, MaterialRowData, EPSILON


def assert_ratio_valid(testcase, result, constraints):
    testcase.assertTrue(result.possible, result.message)
    for material, (min_ratio, max_ratio) in constraints.items():
        ratio = result.material_mbs.get(material, 0) / result.total_mb * 100
        testcase.assertGreaterEqual(ratio + EPSILON, min_ratio)
        testcase.assertLessEqual(ratio - EPSILON, max_ratio)


class FastAlloyCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.calculator = FastAlloyCalculator()

    def test_complex_mb_values(self):
        rows = [
            MaterialRowData(1, "Copper", 7, 144, 60, 70, "red"),
            MaterialRowData(2, "Copper", 9, 100, 60, 70, "red"),
            MaterialRowData(3, "Tin", 5, 111, 10, 20, "white"),
            MaterialRowData(4, "Tin", 8, 72, 10, 20, "white"),
            MaterialRowData(5, "Zinc", 6, 95, 15, 25, "blue"),
            MaterialRowData(6, "Zinc", 4, 137, 15, 25, "blue"),
        ]

        result = self.calculator.calculate(rows, target_mb=2400, mode="Crucible", max_capacity=5000)

        self.assertGreaterEqual(result.total_mb, 2400)
        self.assertLessEqual(result.total_mb, 5000)
        assert_ratio_valid(
            self,
            result,
            {"Copper": (60, 70), "Tin": (10, 20), "Zinc": (15, 25)},
        )
        print("case1", result.total_mb, result.total_mb - 2400, result.item_count, result.material_mbs)

    def test_narrow_vessel_ratio_terminates(self):
        rows = [
            MaterialRowData(1, "Copper", 20, 144, 88, 92, "red"),
            MaterialRowData(2, "Tin", 10, 100, 8, 12, "white"),
        ]

        result = self.calculator.calculate(rows, target_mb=3024, mode="Vessel", max_capacity=3024)

        if result.possible:
            self.assertLessEqual(result.total_mb, 3024)
            self.assertLessEqual(result.slot_count, 4)
            self.assertTrue(all(count < 65 for count in result.row_counts.values()))
            assert_ratio_valid(self, result, {"Copper": (88, 92), "Tin": (8, 12)})
        else:
            self.assertEqual(result.total_mb, 0)
        print("case2", result.possible, result.message)

    def test_min_max_ratio_sum_over_100_is_valid(self):
        rows = [
            MaterialRowData(1, "A", 20, 100, 10, 25, "red"),
            MaterialRowData(2, "B", 20, 100, 10, 25, "green"),
            MaterialRowData(3, "C", 20, 100, 50, 80, "blue"),
        ]

        result = self.calculator.calculate(rows, target_mb=1000, mode="Crucible", max_capacity=3000)

        self.assertTrue(result.possible, result.message)
        self.assertEqual(result.total_mb, 1000)
        assert_ratio_valid(self, result, {"A": (10, 25), "B": (10, 25), "C": (50, 80)})
        print("case3", result.total_mb, result.total_mb - 1000, result.item_count, result.material_mbs)

    def test_single_material_ignores_ratio(self):
        rows = [
            MaterialRowData(1, "Copper", 10, 144, 90, 91, "red"),
        ]

        result = self.calculator.calculate(rows, target_mb=1000, mode="Crucible", max_capacity=3000)

        self.assertTrue(result.possible, result.message)
        self.assertEqual(result.total_mb, 1008)
        self.assertEqual(result.item_count, 7)
        self.assertEqual(result.material_mbs, {"Copper": 1008})

    def test_alloy_calculator_single_material_adapter(self):
        calculator = AlloyCalculator()
        rows = [
            MaterialRowData(1, "Copper", 10, 144, 0, 100, "red"),
        ]

        result = calculator.calculate(rows, "Copper Only", 7, 144, "Crucible", 3000)

        self.assertTrue(result.possible, result.message)
        self.assertEqual(result.total_mb, 1008)
        self.assertEqual(result.leftover_mb, 0)

    def test_same_material_multiple_rows_ignore_ratio(self):
        rows = [
            MaterialRowData(1, "Copper", 10, 100, 0, 100, "red"),
            MaterialRowData(2, "Copper", 5, 144, 0, 100, "red"),
        ]

        result = self.calculator.calculate(rows, target_mb=1000, mode="Crucible", max_capacity=3000)

        self.assertTrue(result.possible, result.message)
        self.assertGreaterEqual(result.total_mb, 1000)
        self.assertEqual(set(result.material_mbs), {"Copper"})

    def test_different_materials_still_apply_ratio(self):
        rows = [
            MaterialRowData(1, "Copper", 20, 100, 60, 70, "red"),
            MaterialRowData(2, "Tin", 20, 100, 30, 40, "white"),
        ]

        result = self.calculator.calculate(rows, target_mb=1000, mode="Crucible", max_capacity=3000)

        self.assertTrue(result.possible, result.message)
        assert_ratio_valid(self, result, {"Copper": (60, 70), "Tin": (30, 40)})

    def test_same_material_conflicting_ratio_values_are_ignored(self):
        rows = [
            MaterialRowData(1, "Copper", 10, 100, 50, 60, "red"),
            MaterialRowData(2, "Copper", 10, 144, 40, 50, "red"),
        ]

        result = self.calculator.calculate(rows, target_mb=1000, mode="Crucible", max_capacity=3000)

        self.assertTrue(result.possible, result.message)
        self.assertGreaterEqual(result.total_mb, 1000)
        self.assertEqual(set(result.material_mbs), {"Copper"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
