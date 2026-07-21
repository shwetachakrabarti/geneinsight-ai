# Model Card

## Model Name

GeneInsight AI Evidence Prioritizer

## Intended Use

Research-oriented triage of candidate genomic variants by combining variant annotation and RNA expression evidence. The output is intended to help prioritize variants for manual review, literature follow-up, or downstream analysis.

## Not Intended For

- Clinical diagnosis
- Treatment recommendation
- Patient management
- Automated pathogenicity classification

## Inputs

- Variant annotations in TSV format
- Optional RNA-seq differential expression table

## Outputs

- Ranked variant table
- Priority label
- Evidence summary
- Markdown report
- LLM-ready evidence prompt

## Approach

The current version uses an interpretable weighted evidence model. It is intentionally transparent and easy to audit. It should be treated as an AI-assisted prioritization prototype rather than a validated clinical model.

## Limitations

- Example data is synthetic and simplified.
- Weights are domain-informed, not trained on a large curated truth set.
- The tool does not perform variant calling, annotation, transcript quantification, or literature retrieval.
- Clinical interpretation requires expert review and validated pipelines.

## Responsible Use

Use this tool for research, training, portfolio demonstration, and prototype development only. Always verify results with trusted databases, validated pipelines, and qualified domain experts.

