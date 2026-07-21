import unittest

from geneinsight_ai.data_models import ExpressionRecord, VariantRecord
from geneinsight_ai.scoring import EvidenceScorer


class EvidenceScorerTests(unittest.TestCase):
    def setUp(self):
        self.scorer = EvidenceScorer()

    def test_pathogenic_rare_cancer_variant_scores_high(self):
        variant = VariantRecord(
            sample_id="S1",
            chrom="17",
            pos=7579472,
            ref="G",
            alt="A",
            gene="TP53",
            transcript="NM_000546",
            consequence="missense_variant",
            clinvar="pathogenic",
            gnomad_af=0.00002,
            cosmic_count=100,
            cancer_gene=True,
        )
        expr = ExpressionRecord(gene="TP53", log2fc=1.8, padj=0.003)
        result = self.scorer.score(variant, expr)

        self.assertEqual(result.priority_label, "High")
        self.assertGreaterEqual(result.priority_score, 75)
        self.assertIn("TP53", result.evidence_summary)

    def test_common_benign_variant_is_deprioritized(self):
        variant = VariantRecord(
            sample_id="S1",
            chrom="5",
            pos=112175211,
            ref="C",
            alt="T",
            gene="APC",
            transcript="NM_000038",
            consequence="synonymous_variant",
            clinvar="benign",
            gnomad_af=0.083,
            cosmic_count=0,
            cancer_gene=True,
        )
        result = self.scorer.score(variant, None)

        self.assertEqual(result.priority_label, "Low")
        self.assertLess(result.priority_score, 45)

    def test_rank_orders_highest_score_first(self):
        variants = [
            VariantRecord("S1", "1", 10, "A", "G", "GENE1", "TX1", "synonymous_variant", "benign", 0.1, 0, False),
            VariantRecord("S1", "2", 20, "C", "T", "GENE2", "TX2", "stop_gained", "pathogenic", 0.0001, 50, True),
        ]
        ranked = self.scorer.rank(variants, {})

        self.assertEqual(ranked[0].variant.gene, "GENE2")


if __name__ == "__main__":
    unittest.main()

