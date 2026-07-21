import tempfile
import unittest
from pathlib import Path

from geneinsight_ai.cli import main


class CliTests(unittest.TestCase):
    def test_cli_writes_ranked_table_and_report(self):
        repo = Path(__file__).resolve().parents[1]
        variants = repo / "data" / "examples" / "sample_variants.tsv"
        expression = repo / "data" / "examples" / "sample_expression.tsv"

        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir) / "ranked.tsv"
            report = Path(tmpdir) / "report.md"
            exit_code = main(
                [
                    "--variants",
                    str(variants),
                    "--expression",
                    str(expression),
                    "--out",
                    str(out),
                    "--report",
                    str(report),
                    "--top-n",
                    "3",
                ]
            )

            self.assertEqual(exit_code, 0)
            self.assertTrue(out.exists())
            self.assertTrue(report.exists())
            ranked_text = out.read_text(encoding="utf-8")
            report_text = report.read_text(encoding="utf-8")
            self.assertIn("priority_score", ranked_text)
            self.assertIn("GeneInsight AI Report", report_text)
            self.assertIn("LLM-Ready Evidence Prompt", report_text)


if __name__ == "__main__":
    unittest.main()

