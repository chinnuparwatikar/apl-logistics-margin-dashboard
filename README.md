# Workforce Attrition Risk Hotspots

A privacy-conscious, workspace-file-driven Streamlit dashboard for descriptive workforce attrition analysis.

## Run locally

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. The dashboard loads only `Palo Alto Networks.csv` from the same directory as `app.py`; no fallback dataset is used.

The required CSV must remain in the workspace with the application. If the file is missing or unreadable, the app stops with a clear source error.

## Required CSV columns

`Attrition`, `Department`, `JobRole`, `Age`, `Gender`, `MaritalStatus`, `Education`, `EducationField`, `YearsAtCompany`, `YearsSinceLastPromotion`, `OverTime`, `BusinessTravel`, and `DistanceFromHome`.

Spaced alternatives such as `Job Role`, `Marital Status`, `Education Field`, `Over Time`, and `Business Travel` are accepted. Attrition accepts `Yes/No`, `1/0`, and common equivalent labels.

## Interpretation

All rates are observed exits divided by employees in the current segment and filter scope. A segment with fewer than 10 employees is labeled small sample. The app is descriptive only and does not establish causality or produce individual risk scores.

The sidebar supports department, job-role, tenure, age, education level, overtime, travel, and demographic filters. The Functional hotspots tab includes department and job-role rankings plus a department-by-job-role heatmap.
