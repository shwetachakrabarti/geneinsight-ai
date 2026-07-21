.PHONY: demo test clean

demo:
	PYTHONPATH=src python -m geneinsight_ai \
		--variants data/examples/sample_variants.tsv \
		--expression data/examples/sample_expression.tsv \
		--out reports/ranked_variants.tsv \
		--report reports/geneinsight_report.md \
		--top-n 5

test:
	PYTHONPATH=src python -m unittest discover -s tests

clean:
	rm -f reports/ranked_variants.tsv reports/geneinsight_report.md

