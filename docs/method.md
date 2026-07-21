# Method

GeneInsight AI prioritizes variants by combining multiple evidence channels into an interpretable score.

## Evidence Channels

The current prototype uses:

- Variant consequence: high-impact consequences such as stop-gained, frameshift, and splice-site events receive higher points.
- Clinical annotation: pathogenic and likely pathogenic ClinVar-style labels increase priority, while benign labels reduce it.
- Population frequency: rare variants receive higher priority; common variants are penalized.
- Cancer relevance: cancer gene flags and COSMIC recurrence counts add disease relevance.
- RNA-seq expression support: significant differential expression adds transcriptomic support.

## Score Interpretation

The final score is mapped to:

- High: score >= 75
- Medium: score >= 45 and < 75
- Low: score < 45

Every record includes top evidence contributions so the result can be audited.

## Why Explainable Scoring?

In early-stage genomic triage, interpretability is often more useful than a black-box prediction. This project uses a transparent evidence model to show how an AI-assisted prioritization system can be built, validated, and extended. The structure can later support supervised learning, graph-based features, or retrieval-augmented literature evidence.

## Extension Ideas

- Replace tabular examples with VCF/MAF parsing.
- Add real annotation APIs for ClinVar, Ensembl, Open Targets, or CIViC.
- Add learned weights from curated pathogenic and benign variants.
- Add a Streamlit interface for variant review.
- Add a Nextflow wrapper for reproducible workflow execution.
- Add RAG-based literature summarization for top-ranked candidates.

