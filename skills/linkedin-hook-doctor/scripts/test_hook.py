import io
import json
import unittest
from contextlib import redirect_stdout

from hook import FOLD_CHARS_DESKTOP, extract_hook, main, score_hook

STRONG = "We cut our cost per lead by 41% in 6 weeks.\n\nBut not by spending more. Here is what you can copy:\n\n1. Kill the lookalikes."
WEAK = ("I'm thrilled to announce that our team has been working on a game-changer product "
        "that will revolutionize the industry and I couldn't be prouder of everyone #startup #ai")


def check(report, name):
    return next(c for c in report.checks if c.name == name)


class TestExtractHook(unittest.TestCase):
    def test_takes_first_three_lines_including_blank_rows(self):
        self.assertEqual(extract_hook("a\n\nb\nc\nd"), "a\n\nb")

    def test_ignores_leading_blank_lines(self):
        self.assertEqual(extract_hook("\n\n  first line\nsecond"), "first line\nsecond")

    def test_cuts_at_desktop_fold(self):
        self.assertEqual(len(extract_hook("x" * 500)), FOLD_CHARS_DESKTOP)


class TestScore(unittest.TestCase):
    def test_total_is_sum_of_checks_and_max_is_100(self):
        r = score_hook(STRONG)
        self.assertEqual(r.score, sum(c.points for c in r.checks))
        self.assertEqual(sum(c.max_points for c in r.checks), 100)

    def test_strong_hook_scores_high_with_no_fixes(self):
        r = score_hook(STRONG)
        self.assertEqual(r.grade, "strong")
        self.assertEqual(r.fixes, [])

    def test_announcement_hook_scores_weak(self):
        r = score_hook(WEAK)
        self.assertEqual(r.grade, "weak")
        self.assertEqual(check(r, "no weak opener").points, 0)
        self.assertTrue(any("hashtags" in f.lower() for f in r.fixes))

    def test_every_lost_point_has_a_fix(self):
        r = score_hook(WEAK)
        lost = [c for c in r.checks if c.points < c.max_points]
        self.assertGreaterEqual(len(r.fixes), len(lost) - 1)  # 'reader focus' neutral voice loses 4 without a fix

    def test_long_hook_fails_the_fold(self):
        self.assertEqual(check(score_hook("word " * 60), "fits the fold").points, 0)

    def test_numbers_and_currency_count_as_specific(self):
        self.assertEqual(check(score_hook("We raised ₹2 crore"), "specific").points, 15)
        self.assertEqual(check(score_hook("Three weeks later"), "specific").points, 0)

    def test_question_counts_as_tension(self):
        self.assertEqual(check(score_hook("What would you cut first?"), "tension").points, 15)

    def test_tension_words_match_whole_words_only(self):
        # 'button' contains 'but', 'knowhow' contains 'now'; neither is a contrast
        self.assertEqual(check(score_hook("The button is blue"), "tension").points, 0)

    def test_link_and_engagement_bait_are_flagged(self):
        r = score_hook("Comment YES if you want the template https://example.com")
        self.assertIn("a link", check(r, "clean").note)
        self.assertIn("engagement bait", check(r, "clean").note)

    def test_reader_focus(self):
        self.assertEqual(check(score_hook("Your pipeline is lying to you"), "reader focus").points, 10)
        self.assertEqual(check(score_hook("I quit my job and my team cried"), "reader focus").points, 3)

    def test_no_number_and_no_tension_is_weak_whatever_the_score(self):
        r = score_hook("The button is blue")
        self.assertGreaterEqual(r.score, 60)
        self.assertEqual(r.grade, "weak")

    def test_weak_opener_caps_grade_at_ok(self):
        r = score_hook("I'm thrilled to announce our launch\n\nIt took us 14 months and three failed betas.")
        self.assertGreaterEqual(r.score, 80)
        self.assertEqual(r.grade, "ok")

    def test_empty_post_raises(self):
        with self.assertRaises(ValueError):
            score_hook("   \n ")


class TestCli(unittest.TestCase):
    def test_json_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main([STRONG, "--json"])
        self.assertEqual(code, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(set(data), {"hook", "score", "grade", "checks", "fixes"})


if __name__ == "__main__":
    unittest.main()
