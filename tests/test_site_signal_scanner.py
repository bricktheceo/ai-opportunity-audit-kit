import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "site_signal_scanner.py"
spec = importlib.util.spec_from_file_location("site_signal_scanner", SCRIPT)
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


class SiteSignalScannerTests(unittest.TestCase):
    def test_score_prioritizes_revenue_signals(self):
        html = """
        <script>contact form should not count here</script>
        <h1>Schedule emergency HVAC repair</h1>
        <p>Call for a same day estimate and pricing. FAQ and reviews available.</p>
        """
        report = scanner.build_report("sample", "https://example.com", html)
        categories = [row["category"] for row in report["signals"]]
        self.assertEqual(set(categories[:3]), {"booking/scheduling", "lead capture", "urgency/local service"})
        self.assertIn("faq/support", categories)

    def test_markdown_renderer_contains_priority_and_next_step(self):
        report = scanner.build_report("sample", "https://example.com", "Book a quote now")
        markdown = scanner.render_markdown(report)
        self.assertIn("# AI Opportunity Signal Scan", markdown)
        self.assertIn("priority 3/3", markdown)
        self.assertIn("**Next:**", markdown)

    def test_json_report_has_stable_shape(self):
        report = scanner.build_report("sample", "saved-page.html", "No matching business copy")
        self.assertEqual(set(report), {"title", "url", "domain", "signal_count", "signals", "next_step"})
        self.assertIsInstance(report["signals"], list)


if __name__ == "__main__":
    unittest.main()
