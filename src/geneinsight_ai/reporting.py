from __future__ import annotations

from datetime import date
from pathlib import Path

from .data_models import RankedVariant


def generate_markdown_report(
    ranked: list[RankedVariant],
    output_path: str | Path,
    top_n: int = 10,
) -> None:
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    top_records = ranked[:top_n]

    lines: list[str] = [
        "# GeneInsight AI Report",
        "",
        f"Generated: {date.today().isoformat()}",
        "",
        "## Summary",
        "",
        (
            f"GeneInsight AI prioritized {len(ranked)} variants using interpretable "
            "variant-level, population, recurrence, cancer-gene, and RNA expression evidence."
        ),
        "",
        "This report is intended for research triage only and is not a clinical diagnostic output.",
        "",
        "## Top Prioritized Variants",
        "",
    ]

    for rank, item in enumerate(top_records, start=1):
        variant = item.variant
        expression = item.expression
        lines.extend(
            [
                f"### {rank}. {variant.gene} - {variant.variant_id} ({item.priority_label})",
                "",
                f"- Score: {item.priority_score:.1f}",
                f"- Consequence: {variant.consequence}",
                f"- ClinVar: {variant.clinvar or 'not provided'}",
                f"- gnomAD AF: {variant.gnomad_af if variant.gnomad_af is not None else 'not provided'}",
                f"- COSMIC count: {variant.cosmic_count}",
                f"- Cancer gene flag: {variant.cancer_gene}",
            ]
        )
        if expression is None:
            lines.append("- RNA expression: no matched expression result")
        else:
            lines.append(
                f"- RNA expression: log2FC={expression.log2fc}, padj={expression.padj}"
            )
        lines.extend(["", "**Evidence contributions**", ""])
        for contribution in item.contributions[:6]:
            lines.append(
                f"- {contribution.feature}: {contribution.points:+.1f} - {contribution.rationale}"
            )
        lines.extend(["", f"**Interpretation note:** {item.evidence_summary}", ""])

    lines.extend(
        [
            "## Method",
            "",
            (
                "The scoring model is an interpretable weighted evidence model. It assigns "
                "points for variant consequence, clinical annotation, population rarity, "
                "cancer relevance, recurrence evidence, and matched RNA-seq expression support. "
                "The goal is transparent triage, not a replacement for expert review."
            ),
            "",
            "## LLM-Ready Evidence Prompt",
            "",
            "Use this prompt with a literature-aware model or retrieval system:",
            "",
            "```text",
            build_llm_prompt(top_records),
            "```",
            "",
        ]
    )

    out_path.write_text("\n".join(lines), encoding="utf-8")


def build_llm_prompt(ranked: list[RankedVariant]) -> str:
    candidate_lines = []
    for item in ranked:
        variant = item.variant
        expr = item.expression
        expression_text = "no matched RNA expression"
        if expr is not None:
            expression_text = f"log2FC={expr.log2fc}, padj={expr.padj}"
        candidate_lines.append(
            (
                f"- {variant.gene} {variant.variant_id}; consequence={variant.consequence}; "
                f"ClinVar={variant.clinvar}; gnomAD_AF={variant.gnomad_af}; "
                f"COSMIC_count={variant.cosmic_count}; RNA={expression_text}; "
                f"priority_score={item.priority_score:.1f}"
            )
        )

    return "\n".join(
        [
            "You are assisting with research-only genomic variant interpretation.",
            "For the candidate variants below, summarize relevant disease biology,",
            "known pathway context, and whether the RNA expression evidence supports",
            "prioritization. Clearly separate known evidence from hypotheses.",
            "",
            "Candidate variants:",
            *candidate_lines,
            "",
            "Return: 1) concise biological rationale, 2) key databases/papers to check,",
            "3) limitations, and 4) suggested follow-up analyses.",
        ]
    )

