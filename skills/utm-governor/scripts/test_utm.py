import unittest

from utm import audit, build, normalise


class TestNormalise(unittest.TestCase):
    def test_lowercases_and_hyphenates(self):
        self.assertEqual(normalise("  Diwali Sale_2026 "), "diwali-sale-2026")

    def test_collapses_repeated_separators(self):
        self.assertEqual(normalise("a  -  b"), "a-b")


class TestBuild(unittest.TestCase):
    def test_keeps_existing_params_and_fragment(self):
        url = build("https://example.com/p?ref=x#form", source="LinkedIn", medium="Social", campaign="Q4 Launch")
        self.assertEqual(url, "https://example.com/p?ref=x&utm_source=linkedin&utm_medium=social&utm_campaign=q4-launch#form")

    def test_replaces_old_utms(self):
        url = build("https://example.com/?utm_source=old", source="google", medium="cpc", campaign="c")
        self.assertNotIn("old", url)

    def test_maps_source_aliases(self):
        self.assertIn("utm_source=facebook", build("https://example.com", source="FB", medium="cpc", campaign="c"))

    def test_requires_source_medium_campaign(self):
        with self.assertRaises(ValueError):
            build("https://example.com", source="google", medium="cpc", campaign="")

    def test_rejects_relative_urls(self):
        with self.assertRaises(ValueError):
            build("/pricing", source="google", medium="cpc", campaign="c")


class TestAudit(unittest.TestCase):
    def test_clean_link(self):
        self.assertEqual(audit("https://example.com/?utm_source=google&utm_medium=cpc&utm_campaign=sale-2026-10"), [])

    def test_flags_case_and_unknown_medium(self):
        issues = audit("https://example.com/?utm_source=Facebook&utm_medium=Promo Post&utm_campaign=x")
        self.assertTrue(any("should be 'facebook'" in i for i in issues))
        self.assertTrue(any("Unassigned" in i for i in issues))

    def test_paid_social_medium_is_recognised(self):
        self.assertEqual(audit("https://example.com/?utm_source=facebook&utm_medium=paid-social&utm_campaign=x"), [])

    def test_flags_internal_links(self):
        issues = audit("https://www.example.com/a?utm_source=x&utm_medium=email&utm_campaign=y", site="example.com")
        self.assertTrue(any("internal" in i for i in issues))

    def test_flags_utms_after_fragment(self):
        self.assertTrue(any("after '#'" in i for i in audit("https://example.com/#x?utm_source=a")))

    def test_flags_personal_data(self):
        issues = audit("https://example.com/?utm_source=newsletter&utm_medium=email&utm_campaign=c&utm_content=jane@acme.com")
        self.assertTrue(any("personal data" in i for i in issues))

    def test_flags_missing_required(self):
        self.assertIn("missing utm_campaign", audit("https://example.com/?utm_source=a&utm_medium=email"))


if __name__ == "__main__":
    unittest.main()
