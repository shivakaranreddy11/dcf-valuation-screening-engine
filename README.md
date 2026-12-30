# Automated DCF Valuation & Fundamental Financial Screening Engine

A zero-dependency Python + SQL pipeline that stores multi-year financial statements in a normalized relational schema (ANSI SQL compatible with **MySQL** and **SQLite**), computes fundamental quality ratios, estimates **WACC via CAPM**, runs **5-year FCFF Discounted Cash Flow (DCF)** valuations (both Gordon Growth and Exit EV/EBITDA terminal values), generates Bear/Base/Bull scenarios and a 5×5 WACC × terminal-growth sensitivity matrix, and exports an interactive HTML dashboard.

> **Data Note:** Included financials represent *illustrative sample profiles* across IT Services, Consumer Staples, and Industrials (INR Cr) for methodology demonstration — they are not audited filings or investment advice.

## Quick Start

```bash
python3 engine.py
python3 -m unittest test_engine.py
```

Outputs are written to `results/`:
- `dashboard.html` — inline SVG valuation chart, fundamental screening table, and WACC × `g` sensitivity heatmap
- `valuation_summary.csv` & `valuation_summary.json` — structured machine-readable results
- `valuation_report.md` — concise Markdown summary table

## Architecture

- `schema.sql` — normalized relational tables (`companies`, `income_statements`, `balance_sheets`, `cash_flows`)
- `engine.py` — database loader, SQL window-function ratio extractor (`LAG`), CAPM/WACC calculator, FCFF DCF engine, scorecard, and HTML/SVG dashboard generator
- `test_engine.py` — unit tests validating DB integrity, DCF monotonicity, and guardrails

## License

MIT — Gantla Shivakaran Reddy
