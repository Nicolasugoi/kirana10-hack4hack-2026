# Hack4Hack Analytics Challenge 2026 — Round 1 (Kirana10)

Solo entry: Nicolas Setsky. Kirana10 data is fictional/synthetic, generated
for this challenge. No external data used.

## Reproduce Part A

Place the six raw CSVs from `Kirana10_Round1_Dataset.zip` in
`data/Kirana10_Round1_Dataset/` (or pass the folder path), then:

```bash
pip install pandas numpy
python analysis.py                 # prints Part A, writes output/results.json
python make_charts.py              # charts -> output/charts/
pip install reportlab pillow
python make_report.py              # -> output/NicolasSetsky_Round1.pdf
```

`analysis.py` is the single source of truth: it cleans the data, computes all
ten Part A answers and every Part B metric, and writes `output/results.json`.
Charts and the PDF read only that JSON.

## Cleaning rules

1. Exact duplicate rows removed (ingestion retries, 2,886 rows).
2. QA test accounts (`customer_id` starting with `QA`) and lab store `S000`
   removed.
3. Pune stores P01–P03 record paise from 15 Sep 2026 IST (new POS): median GMV
   jumps ₹390 → ₹34,500 overnight, discount cap ₹150 → 15,000, delivery fee
   ₹40 → 4,000. Those amounts are divided by 100. Refunds always record
   rupees and are untouched.
4. All months IST (UTC+5:30), weeks start Monday. Clean delivered orders
   unless a question says otherwise.

## Part A answers

| Q | Answer |
|---|---|
| A1 | 473,660 |
| A2 | ₹24,441,777 |
| A3 | Sep ₹18.13 · Nov −₹69.92 |
| A4 | 7,297 · 71.50% |
| A5 | late 58.52% · on-time 71.75% |
| A6 | B03 · 2026-09-07 |
| A7 | RD1598, RD6214, RD8567, RD9255 · 126 accounts · ₹2,064,098 |
| A8 | v4.9 10.227% · v5.0 7.731% · +0.736 pp within-city · better |
| A9 | 67.31% · ₹432.09 · ₹388.13 |
| A10 | google ₹224.82 · meta ₹181.06 · referral ₹115.74 · influencer ₹3,711.42 · cheapest referral · most expensive influencer |

## Files

- `analysis.py` — cleaning, Part A, Part B metrics
- `make_charts.py` — matplotlib charts
- `make_report.py` — answer sheet + board report PDF
- `output/results.json` — all computed metrics
- `output/NicolasSetsky_Round1.pdf` — submission PDF (page 1 = answer sheet)
- `dashboard.html` — standalone interactive dashboard (bonus, needs hosting)
