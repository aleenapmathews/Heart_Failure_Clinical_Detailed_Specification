# Project 20: Cardiovascular Heart Failure Biomarker Profiling & Mortality Risk Scorer

[![Course](https://img.shields.io/badge/Course-Programming%20in%20Python-blue.svg)](https://duk.ac.in)
[![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 1. Project Overview & Domain Context

- **Institution:** Digital University Kerala (MTech AI / MSc AI)
- **Course:** M4010104 / M4020104 — Programming in Python | **Instructor:** Dr. Sunil TT
- **Dataset:** Heart Failure Clinical Records Dataset on Kaggle (https://www.kaggle.com/datasets/fedesor)

## 2. System Architecture & Pipeline Design

```
raw CSV
   |
   v
ingestion.py   (validate, flag, write clean CSV + audit log)
   |
   v
analyzer.py    (Cohen's d, masks, OLS, pivot, risk score)
   |
   v
visualizer.py  (PNG figures + HTML dashboard)

run_pipeline.py runs all three in order
```

## 3. Installation & Environment Setup

```bash
git clone https://github.com/<your-team>/cardiovascular-risk-profiler.git
cd cardiovascular-risk-profiler
python -m venv venv
source venv/bin/activate # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Execution Instructions

### A. Running the Standalone Application

```bash
python run_pipeline.py --input data/raw/heart_failure_clinical_raw.csv --output-dir data/processed --rep
```

### B. Running the Development Notebook

```bash
jupyter notebook notebooks/development_cycle.ipynb
```

## 5. Key Analytical & Statistical Findings (Q1–Q12 Summary)

| Q     | Task                                               | Result                                                                                                                                       |
| :---- | :------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------- |
| Q1-Q2 | Ingestion and audit                                | 918 raw rows, 917 clean, 1 rejected (RestingBP = 0, line 451), 171 zero-cholesterol rows flagged and median-imputed                          |
| Q3-Q4 | Cohen's d (verified with `np.allclose`)            | Oldpeak 0.886, MaxHR -0.881, Age 0.591                                                                                                       |
| Q5    | High-risk mask (Oldpeak > 2.0 and exercise angina) | 65 patients; 60 are ASY, 5 are not (92% overlap)                                                                                             |
| Q6    | OLS: HeartDisease ~ Oldpeak + MaxHR + Age          | b0 = 1.061, b1 = 0.155, b2 = -0.0062, b3 = 0.0039; R² = 0.283; standardised weights 0.333, -0.320, 0.074                                     |
| Q7    | Chest pain audit                                   | ASY 496 (79.0% disease), NAP 202 (35.1%), ATA 173 (13.9%), TA 46 (43.5%); correlation of cholesterol with disease -0.23 raw vs +0.08 imputed |
| Q8    | Age x MaxHR pivot                                  | Disease rate rises with age (0.40, 0.57, 0.73) and falls as MaxHR rises (Low 0.79, Normal 0.61, High 0.30); under-40s (n=80) excluded        |
| Q9    | Melt and top 5                                     | Most severe: Oldpeak 6.2, cholesterol 603, MaxHR 200, RestingBP 200 (4 ties)                                                                 |
| Q10   | Scatter                                            | Disease points cluster at low MaxHR and high Oldpeak                                                                                         |
| Q11   | Heatmap and boxplot                                | Correlation with disease: Oldpeak +0.40, MaxHR -0.40, Age +0.28; Oldpeak rises from Up to Flat to Down                                       |
| Q12   | Dashboard                                          | Chest-pain dropdown, risk-percentile slider, hover tooltips                                                                                  |

## 6. Standalone Interactive Visualizations

The standalone interactive Plotly dashboard is generated locally as an offline HTML artifact:

- File Location: `reports/interactive_dashboard.html` (viewable directly in any standard web browser wit)

![Dashboard screenshot](reports/figures/ALL.png)
![Dashboard screenshot](reports/figures/ASY.png)
![Dashboard screenshot](reports/figures/ATA.png)
![Dashboard screenshot](reports/figures/NAP.png)
![Dashboard screenshot](reports/figures/TA.png)

## 7. Contributor Git Commit & Pull Request Log Table

| Contributor Name | GitHub Handle     | Assigned Module / Tasks                                                                        | Verified Commit Hash Range                                       | Merged Pull Requests     |
| :--------------- | :---------------- | :--------------------------------------------------------------------------------------------- | :--------------------------------------------------------------- | :----------------------- |
| Aleena P Mathews | `@aleenapmathews` | Ingestion and pipeline (`src/ingestion.py`, `run_pipeline.py`, `README.md`), Q1-Q3, repo setup | `3569f55`, `b3f8d4a`, `6993c08`, `98e3e85`, `b32ac16`            | #1, #2, #5, #7, #13      |
| Arya Ranjith     | `@Arya Ranjith`   | Analyzer (`src/analyzer.py`, `notebooks/development_cycle.ipynb`), Q4-Q9                       | `54829e4`, `8d75475`, `d58f528`, `7ead056`, `68c85d9`, `3319f73` | #4, #6, #8, #9, #11, #12 |
| Kedar L          | `@kedarl-boii`    | Visualizer (`src/visualizer.py`), Q10-Q12                                                      | `377ccf7`, `c4f05aa`, `d8ab616`, `cddca8d`, `a250ddd`, `09a1226` | #3, #10                  |
