# SkillNest Learning — EdTech Revenue, Retention & Gen AI Analytics

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-ETL%20%26%20EDA-150458?logo=pandas&logoColor=white)
![NLP](https://img.shields.io/badge/NLP-English%20%26%20Hinglish-008080)
![License](https://img.shields.io/badge/License-MIT-green)

End-to-end data cleaning, multi-table analytics, bilingual NLP review mining, and Gen AI strategic roadmap across **9 relational EdTech datasets (414,817 raw rows)** covering 2024–2025.

---

## Executive KPI Summary (Cleaned 2024–2025)

| KPI | Verified Value | Context |
|---|---:|---|
| **Cleaned Unique Enrollments** | **60,000** | Deduplicated from raw transaction snapshots |
| **Gross Cash Collected (incl. GST)** | **₹18.51 Cr** | Excludes failed payment attempts |
| **Total Cleaned Refunds** | **₹67.17 Lakhs** | **4.62%** of paid enrollments (+₹26,244.21 over-refund leakage flagged) |
| **Net Revenue (ex-GST, Retained)** | **₹15.01 Cr** | 2024: ₹5.84 Cr → 2025: ₹9.17 Cr (**+57.2% YoY**) |
| **Contribution Margin** | **₹5.79 Cr (38.6%)** | Net Revenue minus Instructor share (₹5.45 Cr), Gateway (₹22.97 L) & Marketing (₹3.55 Cr) |
| **Mature Course Completion Rate** | **32.38%** | Completed vs Dropped (excludes right-censored *In Progress* rows) |
| **Marketing Blended ROAS** | **2.33x** | ₹8.26 Cr attributed revenue on ₹3.55 Cr spend |

---

## Repository Structure

```text
skillnest-edtech-analytics/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── data/
│   ├── README.md                    # Table schemas & foreign key map
│   └── raw/                         # 9 raw relational CSV datasets
├── src/
│   ├── skillnest_etl.py             # Reusable ETL & anomaly remediation pipeline
│   └── skillnest_analysis.py        # End-to-end KPI verification & chart generator
└── outputs/
    ├── data_quality_audit_log.csv   # Full 40-issue remediation log (16,274 records)
    ├── kpi_summary.json             # Machine-readable verified KPI outputs
    └── charts/                      # 6 publication-ready PNG visualisations
```

---

## Data Quality Audit & ETL Highlights

Implemented in `src/skillnest_etl.py`, addressing **40 distinct anomaly categories (16,274 records remediated)**:
* Deduplicated IDs across learners, enrollments (keeping latest progress snapshot), payments, sessions, reviews, and tickets.
* Standardized casing/whitespace/legacy labels (`Bombay`/`Bangalore`, 24 `payment_method` variants, mixed `DD-MM-YYYY` dates, `enrollment_status`, and course categories).
* Corrected financial math mismatches (`amount_payable = net_price + gst_amount`, out-of-range `discount_pct`) and capped **15 over-refund records** flagging **₹26,244.21** in leakage.
* Clipped impossible values (ages, quiz scores > 100%, negative durations/resolution times, ratings outside `[1, 5]`) and flagged orphan foreign keys.

---

## Visual Insights

### 1. Monthly Net Revenue Trajectory
![Monthly Net Revenue](outputs/charts/01_monthly_net_revenue.png)

### 2. Course Category Revenue vs Completion Rate
![Category Revenue vs Completion](outputs/charts/02_category_revenue_completion.png)

### 3. Marketing Channel Blended ROI
![Marketing ROI by Channel](outputs/charts/03_marketing_roi_by_channel.png)
* **83 of 400 campaigns** delivered negative ROI, wasting **₹64.01 Lakhs** in spend (heavily concentrated in Influencer Partnerships and bottom-quartile Instagram ads).

### 4. Checkout Payment Failure Analysis
![Payment Failure Rates](outputs/charts/04_payment_failure_rates.png)
* Failed checkouts represent **₹114.69 Lakhs** in lost gross order value, led by EMI failures (**11.94%**, ₹33.5 L lost) and Net Banking (**8.75%**).

### 5. Bilingual English & Hinglish NLP Review Mining
![NLP Complaint Themes](outputs/charts/05_nlp_complaint_themes.png)
* Analysed across **18,448 non-empty reviews** using strict complaint-phrase regex matching to avoid positive-word false positives.

### 6. Support Ticket Impact on Refunds
![Support Ticket Refund Impact](outputs/charts/06_support_ticket_refund_impact.png)
* Enrollments that raised at least one support ticket refunded at **16.2x** the rate of ticket-free enrollments.

---

## Gen AI Strategic Roadmap (Estimated Impact)

1. **AI Micro-Learning & Early-Warning Nudge Agent:** Automated WhatsApp/Email study coach triggered after inactivity in Weeks 1–3 to address *Lack of time* dropouts (projected lift: ~6–8 pp completion; ~₹50–70 L/yr repeat-LTV upside).
2. **24/7 RAG Multilingual Doubt & Assignment Grader:** Hinglish/English tutor grounded in lecture transcripts prioritising flagship Python & Computer Vision courses rated under 3.1★ (targeting ~40–50% fewer academic tickets).
3. **Marketing Reallocation & AI Creative Testing:** Shift ~₹60 L from negative-ROI paid/influencer campaigns into high-ROAS Email, Referral, and WhatsApp flows (estimated ~₹1.4–1.8 Cr incremental attributed revenue on flat spend).
4. **EMI Checkout Fallback & Video CDN Fix:** Smart EMI → UPI AutoPay/Card retry links + adaptive-bitrate streaming for Android learners (estimated ~₹25–35 L/yr recovered).
5. **Automated Content Freshness Auditor:** Monthly LLM sentiment scan across reviews to flag outdated syllabus/tools on 2020–2022 courses (estimated ~₹15–20 L/yr saved in reduced refunds).

*All projected revenue/retention gains above are strategic estimates based on historical dataset baselines.*

---

## How to Run Locally

```bash
git clone https://github.com/shubhagarwal22/skillnest-edtech-analytics.git
cd skillnest-edtech-analytics
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/skillnest_analysis.py
```

---

## Author

**Shubh Agarwal** — MIS & Data Analyst | Ghaziabad, UP  
Email: shubhagarwal.agarwal@gmail.com | LinkedIn: [linkedin.com/in/shubh-agarwal](https://linkedin.com/in/shubh-agarwal)
