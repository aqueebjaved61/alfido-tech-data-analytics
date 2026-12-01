# Alfido Tech — Task 4 (Open Case): Internship Conversion Funnel & Cohort Completion Analysis

> **Simulated Dataset Notice:** `data/alfido_internship_funnel.csv` (`12,140` raw rows -> `12,000` unique applicants) is an **explicitly synthetic case-study dataset** generated via [`generate_simulated_dataset.py`](generate_simulated_dataset.py) to realistically model Alfido Tech's virtual task-based internship pipeline (`Applied -> Offer Accepted -> Task 1 -> Task 2 -> Task 3 Completed -> Certified / LOR Issued`).

---

## Business Question
**Where do Alfido Tech interns drop off across the 6-stage internship funnel, which intake channels, technical tracks, and onboarding behaviors drive Task 3 completion and certification revenue, and how can Alfido Tech lift end-to-end conversion?**

---

## Key Verified Findings (`12,000` Clean Applicants | `2025-01-01` to `2026-06-30`)

| Funnel Stage | Interns | Cumulative % | Step Retention % |
|---|---:|---:|---:|
| 1. Applied | 12,000 | 100.00% | 100.00% |
| 2. Offer Accepted | 8,965 | 74.71% | 74.71% |
| 3. Task 1 Submitted | 6,189 | 51.58% | 69.04% |
| 4. Task 2 Submitted | 5,034 | 41.95% | 81.34% |
| 5. Task 3 Completed (Cert Eligible) | 3,842 | 32.02% | 76.32% |
| 6. Certified / LOR Issued | 3,027 | 25.22% | 78.79% |

- **Total Verification Revenue:** **INR 567,583** across **2,017 paid direct certifications** (AICTE Portal intakes account for `4,282` applicants at INR 0 verification fee).
- **Offer Dispatch SLA Bottleneck:** Offer acceptance drops **30.88 percentage points** from **86.36%** (`<=24h`) and **78.54%** (`24–48h`) down to **55.48%** when dispatch exceeds `48 hours` (AICTE queue runs slowest at `39.85h` median latency).
- **Week-1 Mentor Onboarding & Community Lift:** Among offer accepters, attending Day-2 Mentor Onboarding lifts Task 1 submission from **46.43% -> 87.54%**, Task 3 completion from **17.39% -> 63.70%**, and Certified/LOR conversion from **13.28% -> 50.54%** while halving median Task 1 start delay (**8.1d -> 3.6d**). Combining Mentor Onboarding + 6+ active Discord days pushes Task 3 completion to **65.32%**.
- **Intake Channel & Track Performance:** **Campus Referral** leads funnel efficiency (`40.44%` Task 3, `INR 91.71` revenue/applicant), **LinkedIn** drives the highest verification revenue (`INR 234,075`), and **Instagram Reels** trails (`26.19%` Task 3). Across tracks, `Data Analytics & BI` (`33.66%`) leads while `AI / Machine Learning` (`29.78%`) shows the highest technical attrition.
- **Predictive Modeling:** Logistic Regression predicting `Task_3_Completed` among offer accepters achieves **0.7859 ROC-AUC** (`73.01%` test accuracy), confirming `Mentor_Session_Attended` (OR `1.942`) and `Discord_Active_Days` (OR `1.669`) as dominant drivers.

---

## Repository Structure

| File | Description |
|---|---|
| [`Alfido_Open_Case_Internship_Funnel.ipynb`](Alfido_Open_Case_Internship_Funnel.ipynb) | Executed end-to-end Jupyter notebook (data cleaning, funnel diagnostics, logistic regression & visualizations) |
| [`Alfido_Open_Case_Presentation.pptx`](Alfido_Open_Case_Presentation.pptx) | Editable 6-slide 16:9 PowerPoint presentation deck |
| [`Alfido_Open_Case_Presentation.pdf`](Alfido_Open_Case_Presentation.pdf) | 6-slide 16:9 widescreen executive PDF presentation |
| [`data/alfido_internship_funnel.csv`](data/alfido_internship_funnel.csv) | Simulated dataset (`12,140` raw rows including injected hygiene imperfections) |
| [`generate_simulated_dataset.py`](generate_simulated_dataset.py) | Deterministic dataset generator (`seed=42`) |
| [`build_task4_notebook.py`](build_task4_notebook.py) | Script that constructs the Task 4 notebook |
| [`build_presentations.py`](build_presentations.py) | Generates both `.pptx` and `.pdf` slide decks from [`outputs/task4_summary.json`](outputs/task4_summary.json) |
| [`outputs/`](outputs/) | High-DPI figures (`01`–`03`) and [`task4_summary.json`](outputs/task4_summary.json) |

---

## How to Reproduce

Using the workspace virtual environment (`../alfido-customer-behavior/.venv`):

```powershell
# 1. Regenerate simulated data (optional)
..\alfido-customer-behavior\.venv\Scripts\python.exe generate_simulated_dataset.py

# 2. Rebuild and execute the Jupyter notebook
..\alfido-customer-behavior\.venv\Scripts\python.exe build_task4_notebook.py
..\alfido-customer-behavior\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=alfido-cba Alfido_Open_Case_Internship_Funnel.ipynb

# 3. Regenerate PowerPoint (.pptx) and Widescreen PDF decks
..\alfido-customer-behavior\.venv\Scripts\python.exe build_presentations.py
```

---

## 5 Strategic Recommendations
1. **Automate `<=24h` Offer Dispatch** (especially for AICTE queues) to recover the **30.9 pp** delayed-offer drop-off.
2. **Make Day-2 Mentor Onboarding & Discord Peer Pods Mandatory** before Task 1 unlock (`17.4% -> 63.7%` Task 3 lift).
3. **Shift Ad Spend from Instagram Reels to Campus Referrals & LinkedIn** to maximize paid verification revenue per applicant.
4. **Add Week-1 Starter Boilerplates & Office Hours** for `AI / Machine Learning`, `Cybersecurity`, and `3-Month Capstone` cohorts.
5. **Offer Portfolio/Career Add-Ons for Free AICTE Finishers** and enforce strict ISO date, categorical enum, and latency-bounds validation in CRM intake forms.
