# Maritime Commercial Analytics: Dry Bulk TCE Forecasting (Team Project)

A 3-person group project building a SQL-to-Python forecasting pipeline and Power BI dashboard to estimate **Time Charter Equivalent (TCE)** daily vessel returns across **Capesize**, **Panamax**, and **Supramax** dry bulk shipping classes.

> **Data Note:** All voyage financials and market series in `data/` are **synthetic datasets** (`1,865` simulated voyages across 50 vessels and 5 trade routes, 2021–2023) created to mirror realistic dry bulk shipping behavior.

---

### Executive Summary

This project links a relational PostgreSQL star schema (`sql/schema.sql`), an analytical reporting view (`sql/analytical_views.sql`), an **XGBoost** regression pipeline (`scripts/1_freight_rate_forecasting.ipynb`), and a Power BI dashboard (`dashboard/maritime_commercial_dashboard.pbix`).

Using a **strict chronological 80/20 train-test split** (sorted by `start_date`) to prevent temporal leakage, the model achieves on the unseen final 20% test set:
* **R²:** `0.8613`
* **MAE:** `$14,755.20 / day`

### Important Note on `dataset_split`
When predictions are written back to `predicted_voyage_financials`, **all 1,865 voyages are preserved** with a `dataset_split` column:
* `'train'` — first 80% chronological voyages (in-sample fit)
* `'test'` — final 20% unseen voyages (strictly out-of-sample)

The headline `R² = 0.8613` and `MAE = $14,755.20/day` are strictly out-of-sample (`dataset_split = 'test'`). The Power BI overview below displays all voyages and can be filtered to `dataset_split = 'test'`.

---

### Dashboard Previews (Power BI)

**Portfolio & Geographic Overview**
![Geographic Overview](dashboard/Screenshot%20(18).png)

**Asset-Class Filtering (Capesize Example: Actual $160.22K vs. Predicted $163.60K)**
![Asset Class Filtering](dashboard/Screenshot%20(19).png)

**Market Cycle Trend (Average Daily TCE, 2021–2023)**
![Market Cycle Trends](dashboard/Screenshot%20(20).png)

---

### Repository Structure

* `data/` — Synthetic CSV dataset (`dim_vessels.csv`, `dim_routes.csv`, `fact_market_data.csv`, `fact_voyages.csv`).
* `sql/schema.sql` — PostgreSQL star schema definitions (primary & foreign keys).
* `sql/analytical_views.sql` — Reporting view `vw_voyage_profitability` (computes revenue, voyage costs, fixed OPEX, net profit, and `tce_per_day`).
* `scripts/load_data_to_postgres.py` — One-command loader that creates tables, imports `data/*.csv`, and builds the reporting view.
* `scripts/1_freight_rate_forecasting.ipynb` — Exploratory analysis, chronological XGBoost training, and prediction write-back with `dataset_split`.
* `dashboard/` — Power BI workbook (`maritime_commercial_dashboard.pbix`) and preview screenshots (`Screenshot (18–20).png`).
* `.env.example` — Template for `DATABASE_URL` (no credentials are committed to Git).
* `requirements.txt` — Python dependencies.

---

### Setup & How to Reproduce

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure PostgreSQL (optional — notebook also runs directly from `data/*.csv`):**
   ```bash
   cp .env.example .env
   # Edit .env with your local PostgreSQL username, password, host, and database name
   python scripts/load_data_to_postgres.py
   ```
4. **Run the forecasting notebook:**
   Open `scripts/1_freight_rate_forecasting.ipynb` in Jupyter or VS Code and run all cells top-to-bottom.
   * If `DATABASE_URL` is set and reachable, the notebook queries `vw_voyage_profitability` and writes predictions back to `predicted_voyage_financials`.
   * If PostgreSQL is not running locally, it automatically loads `data/*.csv` and replicates the exact SQL view logic in pandas (saving predictions to `data/predicted_voyage_financials.csv` locally).

---

### Project Team
* **Nikoletta Moirouli**
* **Ioannis Andronidis**
* **Charalambos Balachamis**
