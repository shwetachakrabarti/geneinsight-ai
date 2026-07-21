from __future__ import annotations

from .data_models import EvidenceContribution, ExpressionRecord, RankedVariant, VariantRecord


HIGH_IMPACT_TERMS = {
    "frameshift_variant",
    "stop_gained",
    "stop_lost",
    "start_lost",
    "splice_acceptor_variant",
    "splice_donor_variant",
}

MODERATE_IMPACT_TERMS = {
    "missense_variant",
    "inframe_deletion",
    "inframe_insertion",
    "protein_altering_variant",
}

LOW_IMPACT_TERMS = {
    "synonymous_variant",
    "intron_variant",
    "utr_variant",
    "3_prime_utr_variant",
    "5_prime_utr_variant",
}


class EvidenceScorer:
    """Interpretable evidence scoring for research-oriented variant triage."""

    def score(
        self,
        variant: VariantRecord,
        expression: ExpressionRecord | None = None,
    ) -> RankedVariant:
        contributions: list[EvidenceContribution] = []
        contributions.extend(self._score_consequence(variant.consequence))
        contributions.extend(self._score_clinvar(variant.clinvar))
        contributions.extend(self._score_population_frequency(variant.gnomad_af))
        contributions.extend(self._score_cancer_relevance(variant.cosmic_count, variant.cancer_gene))
        contributions.extend(self._score_expression(expression))

        total = round(sum(item.points for item in contributions), 1)
        label = self._label(total)
        ranked_contributions = tuple(
            sorted(contributions, key=lambda item: abs(item.points), reverse=True)
        )
        summary = self._summarize(variant, expression, ranked_contributions, total, label)
        return RankedVariant(
            variant=variant,
            expression=expression,
            priority_score=total,
            priority_label=label,
            contributions=ranked_contributions,
            evidence_summary=summary,
        )

    def rank(
        self,
        variants: list[VariantRecord],
        expression_by_gene: dict[str, ExpressionRecord],
    ) -> list[RankedVariant]:
        scored = [
            self.score(variant, expression_by_gene.get(variant.gene))
            for variant in variants
        ]
        return sorted(
            scored,
            key=lambda item: (
                item.priority_score,
                item.variant.cosmic_count,
                item.variant.gene,
            ),
            reverse=True,
        )

    def _score_consequence(self, consequence: str) -> list[EvidenceContribution]:
        normalized = consequence.strip().lower()
        if normalized in HIGH_IMPACT_TERMS:
            return [
                EvidenceContribution(
                    "consequence",
                    30.0,
                    f"{consequence} is predicted to have high functional impact.",
                )
            ]
        if normalized in MODERATE_IMPACT_TERMS:
            return [
                EvidenceContribution(
                    "consequence",
                    18.0,
                    f"{consequence} is predicted to alter protein sequence or structure.",
                )
            ]
        if normalized in LOW_IMPACT_TERMS:
            return [
                EvidenceContribution(
                    "consequence",
                    3.0,
                    f"{consequence} has limited direct coding impact.",
                )
            ]
        return [
            EvidenceContribution(
                "consequence",
                8.0,
                f"{consequence} has uncertain but potentially relevant functional impact.",
            )
        ]

    def _score_clinvar(self, clinvar: str) -> list[EvidenceContribution]:
        normalized = clinvar.strip().lower().replace(" ", "_")
        if normalized in {"pathogenic", "pathogenic/likely_pathogenic"}:
            return [
                EvidenceContribution(
                    "clinical_annotation",
                    30.0,
                    "ClinVar annotation supports pathogenicity.",
                )
            ]
        if normalized in {"likely_pathogenic", "likely-pathogenic"}:
            return [
                EvidenceContribution(
                    "clinical_annotation",
                    24.0,
                    "ClinVar annotation supports likely pathogenicity.",
                )
            ]
        if "conflicting" in normalized:
            return [
                EvidenceContribution(
                    "clinical_annotation",
                    6.0,
                    "ClinVar annotation is conflicting and requires manual review.",
                )
            ]
        if normalized in {"benign", "likely_benign", "benign/likely_benign"}:
            return [
                EvidenceContribution(
                    "clinical_annotation",
                    -20.0,
                    "ClinVar annotation supports benign or likely benign interpretation.",
                )
            ]
        return [
            EvidenceContribution(
                "clinical_annotation",
                2.0,
                "No strong ClinVar pathogenicity label was available.",
            )
        ]

    def _score_population_frequency(self, gnomad_af: float | None) -> list[EvidenceContribution]:
        if gnomad_af is None:
            return [
                EvidenceContribution(
                    "population_frequency",
                    3.0,
                    "Population frequency is missing and should be checked manually.",
                )
            ]
        if gnomad_af <= 0.001:
            return [
                EvidenceContribution(
                    "population_frequency",
                    15.0,
                    f"Variant is rare in population data (gnomAD AF={gnomad_af}).",
                )
            ]
        if gnomad_af <= 0.01:
            return [
                EvidenceContribution(
                    "population_frequency",
                    8.0,
                    f"Variant has low population frequency (gnomAD AF={gnomad_af}).",
                )
            ]
        if gnomad_af > 0.05:
            return [
                EvidenceContribution(
                    "population_frequency",
                    -20.0,
                    f"Variant is common in population data (gnomAD AF={gnomad_af}).",
                )
            ]
        return [
            EvidenceContribution(
                "population_frequency",
                0.0,
                f"Population frequency is not strongly prioritizing (gnomAD AF={gnomad_af}).",
            )
        ]

    def _score_cancer_relevance(
        self,
        cosmic_count: int,
        cancer_gene: bool,
    ) -> list[EvidenceContribution]:
        contributions: list[EvidenceContribution] = []
        if cancer_gene:
            contributions.append(
                EvidenceContribution(
                    "cancer_gene",
                    15.0,
                    "Gene is flagged as cancer-relevant in the input annotation.",
                )
            )
        else:
            contributions.append(
                EvidenceContribution(
                    "cancer_gene",
                    0.0,
                    "Gene is not flagged as cancer-relevant in the input annotation.",
                )
            )

        if cosmic_count >= 20:
            points = 20.0
            rationale = f"Variant/gene has strong recurrence evidence (COSMIC count={cosmic_count})."
        elif cosmic_count >= 5:
            points = 12.0
            rationale = f"Variant/gene has moderate recurrence evidence (COSMIC count={cosmic_count})."
        elif cosmic_count > 0:
            points = 5.0
            rationale = f"Variant/gene has limited recurrence evidence (COSMIC count={cosmic_count})."
        else:
            points = 0.0
            rationale = "No COSMIC recurrence evidence was provided."

        contributions.append(EvidenceContribution("recurrence", points, rationale))
        return contributions

    def _score_expression(
        self,
        expression: ExpressionRecord | None,
    ) -> list[EvidenceContribution]:
        if expression is None:
            return [
                EvidenceContribution(
                    "expression_support",
                    0.0,
                    "No matched RNA expression evidence was provided for this gene.",
                )
            ]
        if expression.log2fc is None or expression.padj is None:
            return [
                EvidenceContribution(
                    "expression_support",
                    0.0,
                    "Expression evidence is incomplete.",
                )
            ]
        abs_fc = abs(expression.log2fc)
        if expression.padj <= 0.05 and abs_fc >= 1.0:
            return [
                EvidenceContribution(
                    "expression_support",
                    15.0,
                    (
                        f"Gene is significantly differentially expressed "
                        f"(log2FC={expression.log2fc}, padj={expression.padj})."
                    ),
                )
            ]
        if expression.padj <= 0.10 and abs_fc >= 0.58:
            return [
                EvidenceContribution(
                    "expression_support",
                    8.0,
                    (
                        f"Gene has suggestive expression support "
                        f"(log2FC={expression.log2fc}, padj={expression.padj})."
                    ),
                )
            ]
        return [
            EvidenceContribution(
                "expression_support",
                0.0,
                "Matched RNA expression evidence is not strongly supportive.",
            )
        ]

    def _label(self, total: float) -> str:
        if total >= 75:
            return "High"
        if total >= 45:
            return "Medium"
        return "Low"

    def _summarize(
        self,
        variant: VariantRecord,
        expression: ExpressionRecord | None,
        contributions: tuple[EvidenceContribution, ...],
        total: float,
        label: str,
    ) -> str:
        top_positive = [item for item in contributions if item.points > 0][:3]
        evidence = "; ".join(item.rationale.rstrip(".") for item in top_positive)
        expression_note = ""
        if expression is not None and expression.log2fc is not None and expression.padj is not None:
            expression_note = f" RNA evidence: log2FC={expression.log2fc}, padj={expression.padj}."
        evidence_sentence = f" {evidence}." if evidence else ""
        return (
            f"{variant.gene} {variant.variant_id} is ranked {label} priority "
            f"(score={total:.1f}).{evidence_sentence}{expression_note}"
        )
