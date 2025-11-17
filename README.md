# Zentel Network Service — Ticket Performance Analysis

## Project Overview

This project analyzes customer support performance at **Zentel Network Services** using real ticket data. The goal is to analyze how well Zentel’s customer support centers perform against their Service Level Agreements (SLAs) and identify key areas of improvement using the data provided and identify areas for improvement.

Key objectives:

* Build a robust ETL pipeline using pandas that ingests, cleans, and enriches multiple tables.
* Implement SLA checks and derive business KPIs from event timestamps.
* Use grouping/aggregation and pivot operations to produce actionable insights.
* Diagnose factors correlated with response delays (basic exploratory causal checks).
* Write unit tests for data cleaning, SLA calculation, and ranking logic.
* Package the work with reproducible structure, README, and tests
---

## Folder Structure

```
zentel_pipeline/
├── pipeline/
│   ├── __init__.py
│   ├── etl.py                # ETL functions
│   ├── analysis.py           # KPI computation and ranking
│   └── viz.py                # Visualizations
├── data/
│   ├── service_data.csv
│   ├── employees.csv
│   └── ... (lookup tables)
├── reports/
│   ├── image/                # Trend charts
│   └── csv/                  # KPI and performance reports
├── tests/
│   ├── test_etl.py
│   ├── test_sla.py
│   └── test_ranking.py
├── main.py                   # Run the pipeline
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ETL Pipeline Workflow

```text
       ┌──────────────┐
       │ Load Tickets │
       └─────┬────────┘
             │
             ▼
       ┌──────────────┐
       │ Clean Tickets│
       └─────┬────────┘
             │
             ▼
       ┌──────────────┐
       │ Enrich Data  │
       │(Employee,    │
       │ Channel,     │
       │ Location,    │
       │ Service)     │
       └─────┬────────┘
             │
             ▼
       ┌──────────────┐
       │ Compute SLA  │
       │ Metrics      │
       └─────┬────────┘
             │
             ▼
       ┌──────────────┐
       │ Analyze &    │
       │ Rank Managers│
       │ & Operators │
       └─────┬────────┘
             │
             ▼
       ┌──────────────┐
       │ Generate     │
       │ Reports &    │
       │ Visualizations│
       └──────────────┘
```

---

## Demo Example

### Running the Pipeline

```bash
(venv) PS C:\Users\Personal\data_epic\week_6\zentel_pipeline> python main.py
INFO - Starting Zentel pipeline... - 2025-11-16 17:18:14,228
INFO - Loaded data/service_data.csv data from the folder - 2025-11-16 17:18:14,274
INFO - Normalized the column name in the dataframe - 2025-11-16 17:18:14,274
INFO - Loaded data/employee.csv data from the folder - 2025-11-16 17:18:14,277
INFO - Normalized the column name in the dataframe - 2025-11-16 17:18:14,277
INFO - Loaded data/channel_type.csv data from the folder - 2025-11-16 17:18:14,279
INFO - Normalized the column name in the dataframe - 2025-11-16 17:18:14,279
INFO - Loaded data/location.csv data from the folder - 2025-11-16 17:18:14,282
INFO - Normalized the column name in the dataframe - 2025-11-16 17:18:14,282
INFO - Loaded data/service_type.csv data from the folder - 2025-11-16 17:18:14,284
INFO - Normalized the column name in the dataframe - 2025-11-16 17:18:14,284
INFO - Cleaning the dataframes - 2025-11-16 17:18:14,284
INFO - changing date columns with object data type to datetime format - 2025-11-16 17:18:14,294
INFO - Replacing missing values with "Unknown" - 2025-11-16 17:18:14,359
INFO - calling enriching method... - 2025-11-16 17:18:14,384
INFO - Checking for duplicates... - 2025-11-16 17:18:14,440
INFO - There are 3086 duplicates in the 9084 records of the data - 2025-11-16 17:18:14,478
INFO - All duplicates removes successfully!!! - 2025-11-16 17:18:14,493
Total size of data after enrichment- 5998
INFO - 
Average Response Time: 273.68 seconds (FAIL) - 2025-11-16 17:18:14,540
INFO - checking manager/operator perfromance - 2025-11-16 17:18:14,541
INFO - Generating escalation report... - 2025-11-16 17:18:14,570
INFO - Analysing Operators perfromance... - 2025-11-16 17:18:15,170
INFO - Generated "ticket_trend_insights" report - 2025-11-16 17:18:17,225
INFO - The end of Zentel pipeline... - 2025-11-16 17:18:21,021
```

This will:

* Load and clean ticket data.
* Enrich tickets with lookup tables.
* Compute SLA metrics.
* Rank managers and operators.
* Save visualizations and reports in `reports/` folder.

---

## Key Functions

### `etl.py`

* `load_tables(path)`: Load CSV/Excel tables.
* `clean_tickets(df)`: Parse datetime, remove duplicates, handle missing/incorrect values.
* `enrich_tickets(df_list)`: Merge tickets with employee, channel, location, and service tables.
* `compute_sla_metrics(df)`: Calculate response time, resolution time, SLA pass/fail, escalation flags.

### `analysis.py`

* `manager_operator_performance(df)`: Groups by manager/operator and ranks based on total tickets, response time, and resolution time.
* Generates performance tables for reporting.

### `viz.py`

* Trends: ticket volume, SLA compliance, fault types, hourly trends.
* Saves plots under `reports/image/`.

---

## SLA Rules

* **Response SLA**: ≤ 10 seconds
* **Resolution SLA**: ≤ 3 hours (180 minutes)
* **Resolution Categories**:

  * <30 mins → Excellent
  * 30–60 mins → Good
  * 60–180 mins → Fair
  * > 180 mins → Critical
* **Escalation**: Resolution >180 minutes

---
## Business Overall Performance

Based on the Zentel pipeline analysis, overall operational performance reflects a mixed but insightful picture: operators consistently demonstrate strong average resolution times, resolving issues efficiently, though they fall short on average response time, indicating slower initial engagement. Performance varies across manager–operator groups, with some operators handling workload and fault categories more effectively than others. Ticket inflow is dominated by the social media channel, suggesting it is the primary driver of operational workload, and also could mean that they have more of gen z has customers while customer end emerges as the most frequent fault type, shaping much of the team’s daily activity. Despite the relatively low escalation rate and solid resolution performance, the persistent response-time gap—especially across the busiest channel—remains the key operational weakness. Overall, the business demonstrates strong capability in closing faults efficiently but requires targeted improvements in responsiveness to enhance service delivery.


## What are the key factors leading to a delay in ticket response time? 

The analysis reveals significant challenges in meeting the response-time SLA across the ticketing system. 82.4% of all tickets exceed the 10-second SLA threshold, indicating widespread operational delays. The average response time is 273.68 seconds (over 4 minutes)—far above the SLA target—while 4,899 tickets exceeded 15 seconds, reinforcing the systemic slowdown.

Performance varies sharply by fault type and time of day. Intrusion-related issues show the highest delay impact, with the longest average response time of over 350 seconds, followed by Power loss (290 secs) and Hardware Failures (270 secs), highlighting fault categories that require deeper process optimization. However, the operator have a good resolution time, but the analysis showed that Router failure and Intrusions has the highest resolution time (160 secs) followed bt Traffic spike (145 secs).

Time-of-day analysis shows night operations (20:00–06:00) remain significantly strained, reaching the slowest response at 23:00 (38.4s average). In contrast, daytime operations have the highest number of issues reolved especially between the hour of 08:00 AM and 19:00 perform strongly. This shows that people that do night shift most likely sleep without closing all the issues raised.

Overall, the findings show that fault type complexity and night-shift staffing limitations are the major contributors to delayed responses. Targeted measures such as specialized training for intrusion-related tickets, boosting night-shift capacity, standardizing resolution procedures, and implementing real-time alerts for slow responses would materially reduce SLA breaches and improve operational responsiveness.

## Which Managers and operators are performing well and which are struggling to meet up with the required resolution Time?
A review of overall performance shows that while response times remain significantly above the 10-second SLA across all managers, workload distribution plays a major role in these outcomes. Victor’s team handles the highest ticket volumes (with operators managing between 366–426 tickets), far more than the teams under Kerry, Seun, and Wale. This heavier workload contributes to higher escalation counts and lower response SLA pass rates within Victor’s group—not necessarily poorer performance, but clear signs of capacity strain. Despite this burden, resolution SLA performance for Victor’s team remains moderately stable (56–62%), showing resilience under pressure. In contrast, Kerry’s team manages smaller ticket loads (216–286) and delivers some of the strongest response–resolution balance, particularly Amelia, Myers, Goodluck, and Kingsley, who combine relatively faster response times with solid resolution SLA pass rates (57–62%). Seun and Wale’s teams show mixed outcomes: standout performers like Vitus, Kola,Myers, Kachi, Bola and Boye have some of the best resolution SLA pass rates (62–65%), while operators such as Mary, Ore, and Akin fall behind with extremely low response SLA pass rates and the longest delays. Overall, the ranking confirms that workload volume and uneven queue distribution are the primary differentiators—not just operator capability.

Recommendations
* Conduct targeted coaching for Victor's team on prioritisation.
* Review workload distribution and shift staffing for Victor’s team, as they also produce the highest escalation volumes.
* Pair high and low performers in a mentorship structure to spread effective habits.
* Enforce strict adherence to SLA timing with real-time alerts triggered at 7 seconds. A first warning can be sent out at 7     secs and second warning at 12 secs. These keeps the operators at their toes as they would want any ticket to breach.
* There can also be a celebration for top operator for the month to encourage healthy competition
  

## Key Insights

* Operators don't comply with the response time howver they have a good resolution time.
* More issues are oepend and resolve during the day than at night 
* The channel with thee highest ticket is the Social media followed by Webform, this shows the customer are internet generation. 
* Most of the ticket raised are completed
* Mid week (Wednesday and Thursday) has the highest ticket volume in the week.
* The customer end fault is acrose the Zones. South South one has the highest number of ticker (1200+). South south does not have Power loss fault type, however they have the highest Router failure (11), Routine service (158) , hardware failure (58) and support network failures (49). There should be optimal backup service for each of the fault failures.

---

## Testing

Run tests to validate core logic:

```bash
(venv) PS C:\Users\Personal\data_epic\week_6\zentel_pipeline> pytest tests -v
===================================================================================================================== test session starts =====================================================================================================================
platform win32 -- Python 3.13.6, pytest-9.0.1, pluggy-1.6.0 -- C:\Users\Personal\data_epic\week_6\zentel_pipeline\venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Personal\data_epic\week_6\zentel_pipeline
plugins: cov-7.0.0
collected 4 items                                                                                                                                                                                                                                              

tests/test_etl.py::test_clean_tickets PASSED                                                                                                                                                                                                             [ 25%] 
tests/test_etl.py::test_enrich_tickets PASSED                                                                                                                                                                                                            [ 50%]
tests/test_ranking.py::test_manager_operator_performance PASSED                                                                                                                                                                                          [ 75%]
tests/test_sla.py::test_sla_calculations PASSED                                                                                                                                                                                                          [100%]

```

Tests cover:

* ETL pipeline correctness
* SLA metrics computation
* Manager/operator ranking


----

## Requirement.txt
``` txt
numpy==2.3.4
openpyxl==3.1.5
packaging==25.0
pandas==2.3.3
pillow==12.0.0
pip==25.3
pluggy==1.6.0
Pygments==2.19.2
pyparsing==3.2.5
pytest==9.0.1
pytest-cov==7.0.0
python-dateutil==2.9.0.post0
pytz==025.2
seaborn==0.13.2
six==1.17.0
tzdata==2025.2
```

