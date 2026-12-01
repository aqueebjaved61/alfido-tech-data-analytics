# Alfido Tech — Data Analytics Internship Portfolio

End-to-end data cleaning, exploratory analysis, statistical modeling, visualization, and executive reporting completed for the **Alfido Tech Data Analytics Internship** (Beginner Level Tasks + Tasks 1–4).

> **Repository & Dataset Links:** GitHub repository: `https://github.com/aqueebjaved61/alfido-tech-data-analytics`. Large raw CSV datasets for Tasks 1–3 are hosted on Google Drive (linked below).

---

## Completed Tasks Overview

| Module | Dataset | Key Methods & Deliverables | Direct Links |
|---|---|---|---|
| **Beginner Level + Task 1: Customer Behavior Analysis** | [Kaggle: Customer Behavior Analysis](https://www.kaggle.com/datasets/bhanupratapbiswas/customer-behavior-analysis) (`250,000` txns / `49,673` customers) | Summary stats, 4 beginner charts, 1-page beginner insights, cleaning & feature engineering, RFM + K-Means (`k=4`), cohort retention, 2×2 Churn/Dormancy matrix, 5 recommendations | [Notebook](alfido-customer-behavior/Alfido_Customer_Behavior_Analysis.ipynb) · [1-Page Submission PDF](alfido-customer-behavior/Task_1_Submission_1Page.pdf) · [Full 6-Page Report](alfido-customer-behavior/Alfido_Customer_Behavior_Report.pdf) |
| **Task 2: Sales Performance Analysis** | [Kaggle: Superstore Sales](https://www.kaggle.com/datasets/bhanupratapbiswas/superstore-sales) (`9,799` clean items / `4,922` orders) | Date/encoding/ZIP cleaning, KPI audit, YoY growth vs. AOV compression (`-14.2%`), Q4/Sep–Dec seasonality (`51.8%`), Pareto 80/20 (`22.1%` SKUs = `80%` sales), interactive browser dashboard, 5 tactical improvements | [Notebook](alfido-sales-performance/Alfido_Sales_Performance_Analysis.ipynb) · [1-Page Submission PDF](alfido-sales-performance/Task_2_Submission_1Page.pdf) · [Full 5-Page Report](alfido-sales-performance/Alfido_Sales_Performance_Report.pdf) · [Interactive HTML Dashboard](alfido-sales-performance/Alfido_Sales_Dashboard.html) |
| **Task 3: Website Traffic Analysis** | [Kaggle: Website Traffic Analysis](https://www.kaggle.com/datasets/bhanupratapbiswas/website-traffic-analysis) (`226,278` log events / `3,839` links) | Event log audit (preserving `103,711` concurrent hits), `pageview -> preview -> click` funnel (`39.24%` CTR), preview cannibalization (`r = -0.4782`), MENA/India/US geo disparities, 5 conversion optimizations | [Notebook](alfido-website-traffic/Alfido_Website_Traffic_Analysis.ipynb) · [1-Page Submission PDF](alfido-website-traffic/Task_3_Submission_1Page.pdf) · [Full 4-Page Report](alfido-website-traffic/Alfido_Website_Traffic_Report.pdf) |
| **Task 4 (Open Case): Internship Conversion Funnel** | Simulated Alfido Tech Funnel (`12,000` clean interns, explicitly synthetic) | 6-stage funnel (`Applied -> Certified`), offer dispatch SLA (`<=24h` vs `>48h`), mentor onboarding & Discord lift, channel economics, Logistic Regression (`0.786` ROC-AUC), editable `.pptx` + 16:9 `.pdf` deck | [Notebook](alfido-open-case/Alfido_Open_Case_Internship_Funnel.ipynb) · [Task 4 README](alfido-open-case/README.md) · [1-Page Submission PDF](alfido-open-case/Task_4_Submission_1Page.pdf) · [PPTX Deck](alfido-open-case/Alfido_Open_Case_Presentation.pptx) · [PDF Deck](alfido-open-case/Alfido_Open_Case_Presentation.pdf) |

---

## Datasets & Large Assets (Google Drive)
To keep this GitHub repository lightweight, large raw Kaggle CSV files (>20 MB each) are excluded via [`.gitignore`](.gitignore) and hosted on Google Drive:
- **Task 1 (`ecommerce_customer_data_custom_ratios.csv` & `ecommerce_customer_data_large.csv`):**
  - [Drive File 1](https://drive.google.com/file/d/1En8d3nAePdebwtlQttfV4drmCk5UDA_C/view?usp=drive_link)
  - [Drive File 2](https://drive.google.com/file/d/1aOaHixkNDnlu4fqb1iqGO7T_nR_GccmG/view?usp=drive_link)
- **Task 2 (`superstore_final_dataset.csv`):** [Drive Link](https://drive.google.com/file/d/1noUbZkt1OPhYaNTbckQsnyg7F8R38ifg/view?usp=drive_link) (also tracked directly in `alfido-sales-performance/data/`)
- **Task 3 (`traffic.csv`):** [Drive Link](https://drive.google.com/file/d/1U5t5frUbBJ6y-nWr1oySOfR-1qlHdAgl/view?usp=drive_link)
- **Task 4 (`alfido_internship_funnel.csv`, simulated):** Tracked directly in [`alfido-open-case/data/`](alfido-open-case/data/alfido_internship_funnel.csv)

---

## Environment & Reproduction
All notebooks and report generators execute cleanly in Python `3.10` using `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`, `scipy`, `reportlab`, and `python-pptx`. See [`INTERNSPARK_SUBMISSION_CHECKLIST.md`](INTERNSPARK_SUBMISSION_CHECKLIST.md) for upload and portal submission steps.
