from __future__ import annotations

import argparse
from pathlib import Path

from .io import read_expression, read_variants, write_ranked_variants
from .reporting import generate_markdown_report
from .scoring import EvidenceScorer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="geneinsight-ai",
        description="Explainable AI-style prioritization of genomic variants with RNA-seq evidence.",
    )
    parser.add_argument(
        "--variants",
        required=True,
        help="Input TSV with variant annotations.",
    )
    parser.add_argument(
        "--expression",
        default=None,
        help="Optional RNA-seq expression TSV keyed by gene.",
    )
    parser.add_argument(
        "--out",
        default="reports/ranked_variants.tsv",
        help="Output ranked TSV path.",
    )
    parser.add_argument(
        "--report",
        default="reports/geneinsight_report.md",
        help="Output Markdown report path.",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=10,
        help="Number of top records to include in the Markdown report.",
    )
    return parser


def run(args: argparse.Namespace) -> int:
    variants = read_variants(args.variants)
    expression = read_expression(args.expression)
    ranked = EvidenceScorer().rank(variants, expression)

    write_ranked_variants(args.out, ranked)
    generate_markdown_report(ranked, args.report, top_n=args.top_n)

    print(f"Wrote ranked variants: {Path(args.out)}")
    print(f"Wrote report: {Path(args.report)}")
    print(f"Top candidate: {ranked[0].variant.gene} ({ranked[0].priority_label}, score={ranked[0].priority_score:.1f})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run(args)

