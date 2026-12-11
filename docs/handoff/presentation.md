# Presentation guide

## 30 seconds

I built a local warehouse for a fictional retailer in Python, DuckDB, dbt
and Parquet. It handles full and incremental loads, quarantines invalid rows,
and uses effective-dated customer and product dimensions. I separated sales
from captured cash and used a tested candidate database to protect published
results on failures.

## Two minutes

Describe three reporting consumers and why fragmented grains block a trusted
measure. Explain immutable bronze batches, checksums, version-aware silver,
and the half-open customer interval. Use O004 to show the late-customer
repair. Explain that business-date FX applies independently to orders,
payments and refunds. Close with the failure test that preserves the prior
database and the reproducible partition benchmark.

## Five minutes

1. Draw the layers and open the source contracts.
2. Run the generator, managed pipeline and bounded baseline build.
3. Query O004 in both databases and trace its customer version.
4. Show why 1191.25 USD net sales and 961.22 USD net cash both reconcile.
5. Open the missing-FX test and the run journal.
6. Compare the Parquet plans and discuss limitations.

For a longer architecture discussion, explain point-in-time repair, local
file promotion and the distributed alternative in the
[technical design](technical-design.md). Use the
[interview scenarios](interview.md) to rehearse follow-ups about scale,
CDC, failure recovery and financial controls.
