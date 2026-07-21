from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VariantRecord:
    sample_id: str
    chrom: str
    pos: int
    ref: str
    alt: str
    gene: str
    transcript: str
    consequence: str
    clinvar: str
    gnomad_af: float | None
    cosmic_count: int
    cancer_gene: bool

    @property
    def variant_id(self) -> str:
        return f"{self.chrom}:{self.pos}:{self.ref}>{self.alt}"


@dataclass(frozen=True)
class ExpressionRecord:
    gene: str
    log2fc: float | None
    padj: float | None


@dataclass(frozen=True)
class EvidenceContribution:
    feature: str
    points: float
    rationale: str


@dataclass(frozen=True)
class RankedVariant:
    variant: VariantRecord
    expression: ExpressionRecord | None
    priority_score: float
    priority_label: str
    contributions: tuple[EvidenceContribution, ...]
    evidence_summary: str

