# Threads & Tempo — Retail Sales Analysis

SQL-based retail analytics and ML-driven revenue attribution for a small apparel brand.

---

## What This Project Does

Two analysis scripts that answer different questions from the same sales dataset:

**`analysis.py` — SQL Analytics (via SQLite in Python)**
- **Discount impact** — revenue, order volume, and revenue-per-unit across discount tiers
- **Repeat purchase rate** — which first-purchase category produces the most loyal customers
- **Market basket analysis** — top 10 product pairs bought by the same customer
- **Accessories attachment rate** — how often each primary category buyer also purchases accessories

**`shap_analysis.py` — ML Revenue Attribution**
- Trains a Random Forest (200 trees) to predict order revenue from category, discount %, unit price, and quantity
- Compares sklearn MDI feature importances vs. SHAP values for a more honest picture
- Breaks down directional SHAP impact — which features push revenue up vs. down and by how much
- Discount interaction analysis — examines whether discount-driven volume actually offsets margin loss

---

## Dataset

`threads_tempo_sales.csv` — ~2,600 rows of retail order transactions

| Column | Description |
|--------|-------------|
| `order_id` | Unique order identifier |
| `customer_id` | Customer identifier |
| `date` | Order date |
| `category` | Product category (e.g., Tees, Hoodies, Accessories) |
| `product_name` | Specific product |
| `quantity` | Units ordered |
| `unit_price` | Price per unit |
| `revenue` | Total order revenue |
| `discount_pct` | Discount applied (%) |

---

## Setup

```bash
pip install -r requirements.txt
```

**requirements.txt includes:** pandas, scikit-learn, shap

---

## Running the Analysis

```bash
# SQL-based retail analytics
python analysis.py

# ML feature importance + SHAP attribution
python shap_analysis.py
```

---

## Key Questions Answered

- Do discounts grow revenue or just shift it? *(Query A + SHAP discount interaction)*
- Which product category earns the most repeat buyers? *(Query B)*
- What products are natural bundles? *(Query C — market basket)*
- Who buys accessories, and what did they buy first? *(Query D)*
- Which factors actually drive revenue — price, volume, or discount? *(SHAP analysis)*

---

## Skills Demonstrated

- SQL analytics in Python (SQLite, pandas `read_sql`, CTEs, window logic)
- Market basket analysis without a library — pure SQL self-join approach
- Random Forest training with sklearn
- SHAP explainability — moving beyond black-box feature importances
- Directional analysis: not just *what matters*, but *how* it matters
