from __future__ import annotations

import csv
from pathlib import Path

from .data_models import ExpressionRecord, RankedVariant, VariantRecord


VARIANT_COLUMNS = {
    "sample_id",
    "chrom",
    "pos",
    "ref",
    "alt",
    "gene",
    "transcript",
    "consequence",
    "clinvar",
    "gnomad_af",
    "cosmic_count",
    "cancer_gene",
}

EXPRESSION_COLUMNS = {"gene", "log2fc", "padj"}


def _read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            raise ValueError(f"{path} does not contain a header row")
        return [dict(row) for row in reader]


def _require_columns(path: Path, rows: list[dict[str, str]], required: set[str]) -> None:
    if not rows:
        raise ValueError(f"{path} contains no records")
    observed = set(rows[0])
    missing = sorted(required - observed)
    if missing:
        raise ValueError(f"{path} is missing required columns: {', '.join(missing)}")


def _optional_float(value: str | None) -> float | None:
    if value is None or value.strip() in {"", ".", "NA", "N/A", "None"}:
        return None
    return float(value)


def _optional_int(value: str | None) -> int:
    if value is None or value.strip() in {"", ".", "NA", "N/A", "None"}:
        return 0
    return int(float(value))


def _optional_bool(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "y", "known", "oncogene"}


def read_variants(path: str | Path) -> list[VariantRecord]:
    tsv_path = Path(path)
    rows = _read_tsv(tsv_path)
    _require_columns(tsv_path, rows, VARIANT_COLUMNS)

    variants: list[VariantRecord] = []
    for row in rows:
        variants.append(
            VariantRecord(
                sample_id=row["sample_id"].strip(),
                chrom=row["chrom"].strip(),
                pos=int(row["pos"]),
                ref=row["ref"].strip(),
                alt=row["alt"].strip(),
                gene=row["gene"].strip().upper(),
                transcript=row["transcript"].strip(),
                consequence=row["consequence"].strip(),
                clinvar=row["clinvar"].strip(),
                gnomad_af=_optional_float(row.get("gnomad_af")),
                cosmic_count=_optional_int(row.get("cosmic_count")),
                cancer_gene=_optional_bool(row.get("cancer_gene")),
            )
        )
    return variants


def read_expression(path: str | Path | None) -> dict[str, ExpressionRecord]:
    if path is None:
        return {}
    tsv_path = Path(path)
    rows = _read_tsv(tsv_path)
    _require_columns(tsv_path, rows, EXPRESSION_COLUMNS)

    expression: dict[str, ExpressionRecord] = {}
    for row in rows:
        gene = row["gene"].strip().upper()
        expression[gene] = ExpressionRecord(
            gene=gene,
            log2fc=_optional_float(row.get("log2fc")),
            padj=_optional_float(row.get("padj")),
        )
    return expression


def write_ranked_variants(path: str | Path, ranked: list[RankedVariant]) -> None:
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "rank",
        "sample_id",
        "variant_id",
        "gene",
        "transcript",
        "consequence",
        "clinvar",
        "gnomad_af",
        "cosmic_count",
        "cancer_gene",
        "expression_log2fc",
        "expression_padj",
        "priority_score",
        "priority_label",
        "top_contributions",
        "evidence_summary",
    ]
    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for rank, item in enumerate(ranked, start=1):
            expr = item.expression
            writer.writerow(
                {
                    "rank": rank,
                    "sample_id": item.variant.sample_id,
                    "variant_id": item.variant.variant_id,
                    "gene": item.variant.gene,
                    "transcript": item.variant.transcript,
                    "consequence": item.variant.consequence,
                    "clinvar": item.variant.clinvar,
                    "gnomad_af": "" if item.variant.gnomad_af is None else item.variant.gnomad_af,
                    "cosmic_count": item.variant.cosmic_count,
                    "cancer_gene": item.variant.cancer_gene,
                    "expression_log2fc": "" if expr is None or expr.log2fc is None else expr.log2fc,
                    "expression_padj": "" if expr is None or expr.padj is None else expr.padj,
                    "priority_score": f"{item.priority_score:.1f}",
                    "priority_label": item.priority_label,
                    "top_contributions": "; ".join(
                        f"{c.feature}:{c.points:+.1f}" for c in item.contributions[:4]
                    ),
                    "evidence_summary": item.evidence_summary,
                }
            )

