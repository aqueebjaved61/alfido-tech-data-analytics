# InternSpark / Alfido Tech Submission Checklist

Follow these three steps to publish your work cleanly and submit via [InternSpark Task Submission](https://internspark.in/submission.html).

---

## Step 1: Upload Large Assets to Google Drive
Upload these files to a public (or *"Anyone with the link can view"*) Google Drive folder:
1. **Large Raw Datasets (excluded from GitHub via `.gitignore`):**
   - `alfido-customer-behavior/data/ecommerce_customer_data_custom_ratios.csv` (21.4 MB)
   - `alfido-customer-behavior/data/ecommerce_customer_data_large.csv` (21.3 MB)
   - `alfido-website-traffic/data/traffic.csv` (30.6 MB)
2. **Optional Copies of PDF Reports, 1-Page Summaries, HTML Dashboard & `.pptx` Deck** (useful if InternSpark reviewers prefer Drive previews alongside GitHub).

> **Important:** Right-click the Drive folder -> **Share** -> **General access: Anyone with the link (Viewer)**.

---

## Step 2: Push Code, Notebooks, Visualizations & Reports to GitHub
The standalone repository folder `alfido-tech-portfolio/` is already initialized with `.gitignore` excluding `.venv/`, caches, and >20 MB raw CSVs (`alfido-customer-behavior/data/*.csv`, `alfido-website-traffic/data/*.csv`), and pushed to **`https://github.com/aqueebjaved61/alfido-tech-data-analytics`**.

### Optional: Auto-Inject Your Live Google Drive Folder ID into All 4 One-Page PDFs
Once you upload the large CSVs to Google Drive, replace `<YOUR_DRIVE_FOLDER_ID>` in `build_submission_pdfs.py` and re-run:
```powershell
.\alfido-customer-behavior\.venv\Scripts\python.exe build_submission_pdfs.py
```

---

## Step 3: Copy-Paste Template for `https://internspark.in/submission.html`

Paste and customize the block below (replace `<YOUR_DRIVE_FOLDER_ID>` with your shared Google Drive folder ID):

```text
GitHub Repository (All Tasks + Beginner Level):
https://github.com/aqueebjaved61/alfido-tech-data-analytics

Google Drive Folder (Datasets, Reports & 1-Page Submission Docs):
https://drive.google.com/drive/folders/<YOUR_DRIVE_FOLDER_ID>

--- Task-by-Task Direct Links ---

Beginner Level Tasks + Task 1 (Customer Behavior Analysis):
- Notebook: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-customer-behavior/Alfido_Customer_Behavior_Analysis.ipynb
- 1-Page Executive Summary PDF: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-customer-behavior/Task_1_Submission_1Page.pdf
- Full 6-Page Report PDF: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-customer-behavior/Alfido_Customer_Behavior_Report.pdf

Task 2 (Sales Performance Analysis):
- Notebook: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-sales-performance/Alfido_Sales_Performance_Analysis.ipynb
- 1-Page Executive Summary PDF: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-sales-performance/Task_2_Submission_1Page.pdf
- Full 5-Page Report PDF: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-sales-performance/Alfido_Sales_Performance_Report.pdf
- Interactive HTML Dashboard: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-sales-performance/Alfido_Sales_Dashboard.html

Task 3 (Website Traffic Analysis):
- Notebook: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-website-traffic/Alfido_Website_Traffic_Analysis.ipynb
- 1-Page Executive Summary PDF: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-website-traffic/Task_3_Submission_1Page.pdf
- Full 4-Page Report PDF: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-website-traffic/Alfido_Website_Traffic_Report.pdf

Task 4 (Open Case — Alfido Tech Internship Conversion Funnel, Simulated Dataset):
- Notebook + README: https://github.com/aqueebjaved61/alfido-tech-data-analytics/tree/main/alfido-open-case
- 1-Page Executive Summary PDF: https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-open-case/Task_4_Submission_1Page.pdf
- Presentation Deck (PPTX / PDF): https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/alfido-open-case/Alfido_Open_Case_Presentation.pdf
```
