# Sales Analysis (MySQL + Python)

An analysis of an online shop's sales from January 2025 to November 2026, with an interactive dashboard.

**Live dashboard:** _add your Streamlit link here_

## Questions and findings

| Question | Finding |
|---|---|
| How much did the shop earn? | $496,775 revenue and $139,799 profit (28.1% margin) from 1,802 completed orders |
| When do sales peak? | November and December; the best month was November 2026 ($40,599) |
| Which category is weakest on profit? | Furniture: second-highest revenue ($137,680) but only an 11.8% margin |
| Which region sells most? | North ($198,458), about 40% of revenue |

**Recommendation:** review furniture discounts and supplier costs, because the category sells well but keeps little profit.

## Tools

- **MySQL:** storage and analysis (joins, CTEs, window functions)
- **Python:** pandas, SQLAlchemy, Plotly, Streamlit

## Files

| File | Purpose |
|---|---|
| `sql/01_schema.sql` | Creates the tables |
| `sql/02_analysis.sql` | Answers six business questions |
| `sql/dashboard.sql` | Query used by the dashboard |
| `load_data.py` | Loads the CSV files into MySQL |
| `db.py` | Database connection |
| `app.py` | Dashboard |
| `generate_data.py` | Creates the practice data |

Setup steps are in [GUIDE.md](GUIDE.md).

## About the data

The data is computer-generated for practice and does not describe a real company. The patterns in it
(year-end peak, low furniture margins) were built in by `generate_data.py`.
