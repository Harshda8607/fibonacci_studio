"""
Unit tests for Fibonacci Studio.
Run with:  python -m unittest -v
(The TestApp class drives the real Streamlit app headlessly with AppTest.)
"""

import logging
import unittest

logging.getLogger("streamlit").setLevel(logging.ERROR)   # silence AppTest warnings

from benchmark import format_time, run_benchmark, time_generation
from fibonacci import (GOLDEN_RATIO, MAX_INDEX, MSG_DECIMAL, MSG_EMPTY, MSG_INVALID,
                       MSG_NEGATIVE, build_result, consecutive_ratios,
                       generate_fibonacci, parse_index)


class TestGenerate(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(generate_fibonacci(0), [0])

    def test_one(self):
        self.assertEqual(generate_fibonacci(1), [0, 1])

    def test_five(self):
        self.assertEqual(generate_fibonacci(5), [0, 1, 1, 2, 3, 5])

    def test_ten(self):
        self.assertEqual(generate_fibonacci(10), [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55])

    def test_length_is_n_plus_1(self):
        for n in (0, 1, 7, 50, 300):
            self.assertEqual(len(generate_fibonacci(n)), n + 1)

    def test_recurrence_holds(self):
        seq = generate_fibonacci(200)
        for k in range(2, len(seq)):
            self.assertEqual(seq[k], seq[k - 1] + seq[k - 2])

    def test_exact_big_integers(self):
        self.assertEqual(generate_fibonacci(100)[-1], 354224848179261915075)
        self.assertEqual(generate_fibonacci(200)[-1], 280571172992510140037611932413038677189525)

    def test_max_index_works(self):
        self.assertEqual(len(generate_fibonacci(MAX_INDEX)), MAX_INDEX + 1)

    def test_rejects_bad_values(self):
        for bad in ("abc", "5", 3.5, None, True, [5]):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                generate_fibonacci(bad)
        for bad in (-1, -5, MAX_INDEX + 1):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                generate_fibonacci(bad)


class TestParseIndex(unittest.TestCase):
    def assertMessage(self, text, message):
        with self.assertRaises(ValueError) as ctx:
            parse_index(text)
        self.assertEqual(str(ctx.exception), message)

    def test_valid_numbers(self):
        self.assertEqual(parse_index("0"), 0)
        self.assertEqual(parse_index("  12  "), 12)
        self.assertEqual(parse_index("+7"), 7)
        self.assertEqual(parse_index("007"), 7)
        self.assertEqual(parse_index(MAX_INDEX), MAX_INDEX)

    def test_empty(self):
        for text in ("", "   ", None):
            self.assertMessage(text, MSG_EMPTY)

    def test_negative(self):
        for text in ("-5", "-1", "-99999999999999999999999"):
            self.assertMessage(text, MSG_NEGATIVE)

    def test_invalid_characters(self):
        for text in ("abc", "12abc", "1e3", "1,000", "--5", "5-", "٣", "1_0", "0x10", "NaN"):
            self.assertMessage(text, MSG_INVALID)

    def test_decimals(self):
        for text in ("3.5", "0.0", "-2.5", ".5", "5."):
            self.assertMessage(text, MSG_DECIMAL)

    def test_too_large(self):
        with self.assertRaises(ValueError):
            parse_index(str(MAX_INDEX + 1))
        with self.assertRaises(ValueError):
            parse_index("9" * 5000)

    def test_exact_required_messages(self):
        self.assertEqual(MSG_NEGATIVE, "Negative values are not allowed.")
        self.assertEqual(MSG_EMPTY, "Please enter a Fibonacci index.")
        self.assertEqual(MSG_INVALID, "Please enter a valid integer.")


class TestBuildResult(unittest.TestCase):
    def test_success(self):
        r = build_result(5)
        self.assertEqual(r["status"], "SUCCESS")
        self.assertEqual(r["sequence"], [0, 1, 1, 2, 3, 5])
        self.assertEqual((r["count"], r["final_number"], r["input"]), (6, 5, 5))

    def test_failure_does_not_raise(self):
        for bad in (-5, "abc", None, 2.5):
            r = build_result(bad)
            self.assertEqual(r["status"], "FAILED")
            self.assertTrue(r["error"])


class TestRatios(unittest.TestCase):
    def test_ratios_converge_to_golden_ratio(self):
        ratios = consecutive_ratios(generate_fibonacci(60))
        self.assertAlmostEqual(ratios[-1], GOLDEN_RATIO, places=12)

    def test_first_ratios(self):
        self.assertEqual(consecutive_ratios([0, 1, 1, 2, 3]), [1.0, 2.0, 1.5])

    def test_works_for_huge_numbers(self):
        ratios = consecutive_ratios(generate_fibonacci(MAX_INDEX))
        self.assertAlmostEqual(ratios[-1], GOLDEN_RATIO, places=12)


class TestBenchmark(unittest.TestCase):
    def test_time_is_positive(self):
        self.assertGreater(time_generation(100, number=5, repeat=2), 0)

    def test_run_benchmark_structure(self):
        rows = run_benchmark([100, 10, 100], number=5, repeat=2)
        self.assertEqual([r["n"] for r in rows], [10, 100])          # sorted, de-duplicated
        self.assertEqual(rows[0]["relative"], 1.0)
        for r in rows:
            self.assertEqual(r["elements"], r["n"] + 1)
            self.assertAlmostEqual(r["milliseconds"], r["seconds"] * 1000)

    def test_bigger_input_takes_longer(self):
        small, large = run_benchmark([10, 5000], number=20, repeat=3)
        self.assertGreater(large["seconds"], small["seconds"])

    def test_format_time(self):
        self.assertEqual(format_time(5e-7), "500 ns")
        self.assertEqual(format_time(2.5e-6), "2.50 µs")
        self.assertEqual(format_time(0.0125), "12.500 ms")
        self.assertEqual(format_time(1.5), "1.500 s")


try:
    from streamlit.testing.v1 import AppTest
except ImportError:            # pragma: no cover
    AppTest = None


@unittest.skipIf(AppTest is None, "streamlit is not installed")
class TestApp(unittest.TestCase):
    """End-to-end checks: the real app is run headlessly and its buttons are pressed."""

    def new_app(self):
        at = AppTest.from_file("app.py", default_timeout=60).run()
        self.assertFalse(at.exception, at.exception)
        return at

    @staticmethod
    def button(at, label_part):
        for b in at.button:
            if label_part in b.label:
                return b
        raise AssertionError(f"button containing {label_part!r} not found")

    def generate(self, at, text):
        at.text_input(key="index_input").set_value(text)
        self.button(at, "Generate Sequence").click()
        return at.run()

    def markdown_text(self, at):
        return " ".join(m.value for m in at.markdown)

    def test_app_starts_with_header_and_no_result(self):
        at = self.new_app()
        text = self.markdown_text(at)
        self.assertIn("FIBONACCI STUDIO", text)
        self.assertIn("Explore Numbers. Generate Sequences. Analyze Performance.", text)
        self.assertIsNone(at.session_state.result)

    def test_generate_ten(self):
        at = self.generate(self.new_app(), "10")
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state.result["sequence"], [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55])
        text = self.markdown_text(at)
        self.assertIn("Total Elements", text)
        self.assertIn("Input Index", text)
        self.assertIn("Final Fibonacci Value", text)

    def test_zero_gives_single_element(self):
        at = self.generate(self.new_app(), "0")
        self.assertEqual(at.session_state.result["sequence"], [0])

    def test_validation_messages_shown(self):
        expected = {
            "": "Please enter a Fibonacci index.",
            "-5": "Negative values are not allowed.",
            "abc": "Please enter a valid integer.",
            "3.5": "Decimal values are not allowed.",
        }
        for typed, message in expected.items():
            with self.subTest(typed=typed):
                at = self.generate(self.new_app(), typed)
                self.assertFalse(at.exception)
                self.assertIn(message, self.markdown_text(at))
                self.assertIsNone(at.session_state.result)

    def test_example_button_generates(self):
        at = self.new_app()
        self.button(at, "20").click()
        at.run()
        self.assertEqual(at.session_state.result["input"], 20)
        self.assertEqual(at.session_state.result["final_number"], 6765)

    def test_reset_clears_everything(self):
        at = self.generate(self.new_app(), "10")
        self.button(at, "Reset").click()
        at.run()
        self.assertIsNone(at.session_state.result)
        self.assertEqual(at.text_input(key="index_input").value, "")

    def test_large_index_does_not_crash(self):
        at = self.generate(self.new_app(), "10000")
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state.result["count"], 10001)

    def test_history_regenerate_and_clear(self):
        at = self.generate(self.new_app(), "5")
        at = self.generate(at, "8")
        self.assertEqual([h["n"] for h in at.session_state.history], [8, 5])
        self.button(at, "History").click()
        at.run()
        self.assertFalse(at.exception)
        self.button(at, "Regenerate").click()          # newest entry is n = 8
        at.run()
        self.assertEqual(at.session_state.page, "Generator")
        self.assertEqual(at.session_state.result["input"], 8)
        self.button(at, "History").click()
        at.run()
        self.button(at, "Clear History").click()
        at.run()
        self.assertEqual(at.session_state.history, [])

    def test_visualization_page(self):
        at = self.generate(self.new_app(), "12")
        self.button(at, "Visualization").click()
        at.run()
        self.assertFalse(at.exception, at.exception)
        self.assertEqual(at.slider(key="viz_n").value, 12)
        self.assertIn("How F(7) is built", self.markdown_text(at))

    def test_visualization_with_tiny_input(self):
        at = self.generate(self.new_app(), "0")
        self.button(at, "Visualization").click()
        at.run()
        self.assertFalse(at.exception, at.exception)

    def test_analytics_runs_real_benchmark(self):
        at = self.new_app()
        self.button(at, "Analytics").click()
        at.run()
        self.assertIsNone(at.session_state.bench)           # nothing is faked before the click
        at.select_slider(key="bench_number").set_value(50)
        at.select_slider(key="bench_repeat").set_value(3)
        at.multiselect(key="bench_sizes").set_value([10, 100, 1000])
        self.button(at, "Run Performance Test").click()
        at.run()
        self.assertFalse(at.exception, at.exception)
        rows = at.session_state.bench["rows"]
        self.assertEqual([r["n"] for r in rows], [10, 100, 1000])
        self.assertTrue(all(r["seconds"] > 0 for r in rows))

    def test_analytics_requires_a_size(self):
        at = self.new_app()
        self.button(at, "Analytics").click()
        at.run()
        at.multiselect(key="bench_sizes").set_value([])
        self.button(at, "Run Performance Test").click()
        at.run()
        self.assertFalse(at.exception)
        self.assertIn("Select at least one input size", self.markdown_text(at))


if __name__ == "__main__":
    unittest.main()
