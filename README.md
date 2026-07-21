# GeneInsight AI

Explainable AI-style triage for genomic variants with RNA-seq expression evidence.

GeneInsight AI is a small, GitHub-ready bioinformatics project that ranks candidate variants by combining variant-level evidence, population frequency, known clinical annotations, cancer knowledge-base signals, and RNA expression support. It produces a transparent ranked table plus a Markdown report that explains why each top candidate was prioritized.

This project is designed to demonstrate practical bioinformatics engineering skills: Python, NGS/variant analysis concepts, transcriptomics integration, reproducible CLI workflows, interpretable scoring, automated tests, and scientific reporting.

## Why This Project Matters

Bioinformatics teams often need to triage long lists of variants and connect them with expression-level evidence. A useful first-pass tool should be reproducible, inspectable, and easy to extend. GeneInsight AI is not a clinical diagnostic tool; it is a research-oriented prototype for prioritizing variants and generating evidence summaries.

## Features

- Parses tabular variant files with gene, consequence, allele frequency, ClinVar, COSMIC, and cancer gene annotations.
- Integrates RNA-seq expression results by gene using log2 fold-change and adjusted p value.
- Applies an explainable scoring model with per-feature evidence contributions.
- Produces ranked TSV output and a Markdown report.
- Generates an optional LLM-ready prompt block for literature/evidence summarization.
- Includes example data and tests.
- Uses only the Python standard library for easy setup.

## Repository Structure

```text
geneinsight-ai/
  src/geneinsight_ai/
    cli.py              # Command-line interface
    data_models.py      # Dataclasses for variants, expression, and scores
    io.py               # TSV readers and writers
    reporting.py        # Markdown report generation
    scoring.py          # Explainable evidence scoring model
  data/examples/
    sample_variants.tsv
    sample_expression.tsv
  docs/
    method.md
    model_card.md
    portfolio_pitch.md
  tests/
    test_scoring.py
    test_cli.py
```

## Quick Start

Install in editable mode:

```bash
python -m pip install -e .
```

Run the demo:

```bash
python -m geneinsight_ai \
  --variants data/examples/sample_variants.tsv \
  --expression data/examples/sample_expression.tsv \
  --out reports/ranked_variants.tsv \
  --report reports/geneinsight_report.md \
  --top-n 5
```

If running directly from the repository without installing:

```bash
PYTHONPATH=src python -m geneinsight_ai \
  --variants data/examples/sample_variants.tsv \
  --expression data/examples/sample_expression.tsv \
  --out reports/ranked_variants.tsv \
  --report reports/geneinsight_report.md
```

## Run Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## Example Output

The ranked output includes:

- `priority_score`: total evidence score.
- `priority_label`: High, Medium, or Low.
- `evidence_summary`: short interpretable reason for prioritization.
- `top_contributions`: the highest-impact scoring features.

The Markdown report includes a project summary, methods note, top candidates, expression support, and an LLM prompt that can be used to draft a literature-based interpretation.

## Input Format

Variant input is a TSV file with the following columns:

```text
sample_id  chrom  pos  ref  alt  gene  transcript  consequence  clinvar  gnomad_af  cosmic_count  cancer_gene
```

Expression input is a TSV file with:

```text
gene  log2fc  padj
```

## Example Use Cases

- Prioritize candidate variants from WES/WGS analysis.
- Combine RNA-seq evidence with variant calls.
- Generate transparent evidence summaries for review meetings.
- Demonstrate an explainable AI approach for genomics interpretation.
- Prototype a future Streamlit dashboard or Nextflow workflow component.

## Roadmap

- Add VCF and MAF readers.
- Add optional ClinVar/Ensembl annotation lookups.
- Add a Streamlit dashboard for interactive review.
- Add Snakemake/Nextflow wrappers.
- Add optional embedding/RAG layer for literature summaries.
- Add Dockerfile for reproducible containerized execution.
- Add a CI badge after publishing the repository.

## Suggested GitHub Description

Explainable AI-style variant prioritization tool that integrates NGS variant annotations with RNA-seq expression evidence and generates transparent research-triage reports.

## Disclaimer

This project is for research and portfolio demonstration only. It is not validated for clinical diagnosis, treatment selection, or patient management.
