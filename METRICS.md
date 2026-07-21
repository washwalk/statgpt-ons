# Metric Specifications

These are the reviewed headline measures for Phase 1. They define what the
plugin should answer before any API or presentation details are considered.
The machine-readable definitions live in `statgpt_ons/metric_specs.py`.

| Metric | ONS source | Unit | Period | Adjustment |
| --- | --- | --- | --- | --- |
| CPI inflation | D7G7 / MM23 | percent | month, year-on-year | not seasonally adjusted |
| CPIH inflation | L55O / MM23 | percent | month, year-on-year | not seasonally adjusted |
| Unemployment rate | MGSX / LMS | percent | rolling three months | seasonally adjusted |
| Employment rate | LF24 / LMS | percent | rolling three months | seasonally adjusted |
| Monthly real GDP growth | ECYX / MGDP | percent | month-on-month | seasonally adjusted |
| Mid-year population | UKPOP / POP | persons | year | not applicable |
| Average weekly earnings growth | KAC3 / LMS | percent | rolling three months, year-on-year | seasonally adjusted |
| Average UK house price | UK HPI monthly workbook | GBP | month | not seasonally adjusted |
| Job vacancies | AP2Y / LMS | thousands | rolling three months | seasonally adjusted |

## Query Policy

- An unqualified inflation query means CPI. Explicit CPIH queries use CPIH.
- An unqualified GDP query is ambiguous. The configured GDP measure is monthly
  real GDP growth, not an index, quarterly growth, nominal GDP, or GDP per head.
- Earnings means average weekly earnings growth. Salary and median-pay questions
  are unsupported until separate metrics are defined.
- House prices means the UK average price. Local and regional requests are out
  of scope for Phase 1.
- Vacancies uses the official Vacancy Survey series, not online job adverts.

## Source Decision

The original implementation uses the ONS beta Filter API through `onspy`.
That API does not directly provide most of these headline measures, and some of
its relevant datasets are stale. ONS has also retired its legacy JSON time-series
API. Phase 1 should therefore add a client for the generated CSV downloads on
the eight canonical time-series pages and a versioned-workbook adapter for UK
house prices. The old dataset registry remains in place only until those
fetchers and their fixtures are implemented.

Source mappings were reviewed against ONS pages on 21 July 2026. Automated live
contract tests should detect renamed, stale, or discontinued series.
