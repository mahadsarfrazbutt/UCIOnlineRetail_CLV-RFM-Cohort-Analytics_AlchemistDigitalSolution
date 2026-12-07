# UCI Online Retail II: Customer Analytics & Business Intelligence

An end-to-end data science project exploring customer value and repeat-purchase behavior in the UCI Online Retail II transaction history. It combines RFM segmentation, cohort retention analysis, BG/NBD and Gamma-Gamma customer lifetime value (CLV) forecasting, and an interactive Streamlit dashboard.

The project addresses a practical retail question: which customers drive historical revenue, how does customer activity change after acquisition, and how can teams explore customer groups and campaign assumptions? The analyses support prioritization and investigation; they do not establish causal effects or guarantee campaign outcomes. A separate revenue leakage audit is not implemented in the inspected notebooks or exports, so leakage findings are not claimed.

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Scikit--learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=flat&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=flat&logo=scipy&logoColor=white)](https://scipy.org/)
[![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat&logo=plotly&logoColor=white)](https://plotly.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Lifetimes](https://img.shields.io/badge/Lifetimes-BG%2FNBD%20%2B%20Gamma--Gamma-59666C?style=flat)](https://github.com/CamDavidsonPilon/lifetimes)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Table of Contents

- [Live Dashboard](#live-dashboard)
- [Dashboard Screenshots](#dashboard-screenshots)
- [Dataset Overview](#dataset-overview)
- [Workflow and Methodology](#workflow-and-methodology)
- [Key Business Insights](#key-business-insights)
- [Model Development and Validation](#model-development-and-validation)
- [Interactive Dashboard](#interactive-dashboard)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Usage](#usage)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [Contributing](#contributing)
- [Acknowledgements and References](#acknowledgements-and-references)
- [Author](#author)
- [License](#license)

## Live Dashboard

**Deployment pending.** No verified Streamlit Community Cloud deployment URL or deployment configuration was found in the project.

## Dashboard Screenshots

### 1. Executive Overview

<img width="1836" height="763" alt="image" src="https://github.com/user-attachments/assets/7968f802-536d-4301-be96-db82cd80714b" />


### 2. Cohort & Retention Explorer

<img width="1836" height="826" alt="image" src="https://github.com/user-attachments/assets/f287d95d-881a-4ff5-80a6-693255cd7e0b" />

<img width="1849" height="339" alt="image" src="https://github.com/user-attachments/assets/478081ab-aea8-4973-95bb-af67358ea49b" />


### 3. RFM Segment Explorer

<img width="1859" height="771" alt="image" src="https://github.com/user-attachments/assets/a73982ff-185b-4629-9a5f-3b46cb19b82a" />

<img width="1824" height="837" alt="image" src="https://github.com/user-attachments/assets/7a429009-c823-445b-b370-a91577a27360" />


### 4. Campaign ROI Simulator

<img width="1828" height="827" alt="image" src="https://github.com/user-attachments/assets/cfccc7b3-fb96-4245-b084-7ed327238308" />



## Dataset Overview

The project uses the [UCI Online Retail II dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii), transaction records for a UK-based online retailer. The source workbook contains December 2009–December 2010 and December 2010–December 2011 sheets. The cleaned workbook spans **1 December 2009 through 9 December 2011**.

Relevant transaction fields include invoice number, stock code, product description, quantity, invoice date, unit price, customer ID, and country. The cleaning notebook adds day of week, quarter, and line revenue (`Quantity × UnitPrice`).

Implemented preparation includes concatenating the source sheets, removing the repeated 1–9 December 2010 window from the second sheet, removing exact duplicate rows, standardizing column names and types, and removing five rows with negative unit price. Negative quantities, cancellation invoices, missing customer IDs, and missing descriptions are retained in the cleaned workbook. Customer analyses separately select valid purchases: known customer, non-cancelled invoice, valid date, and positive quantity and unit price. The cleaned workbook has **1,033,031 rows**.

Both the original and cleaned Excel workbooks are present in the project directory.

## Workflow and Methodology

| Stage | Implementation and business question | Project file |
|---|---|---|
| Data preparation | Combines periods, removes repeated overlap and exact duplicates, standardizes fields, and adds date features and line revenue. What transaction data are available for later analysis? | `data_cleaning.ipynb` |
| Customer order aggregation | Filters to eligible positive purchase lines and sums line revenue to customer invoice orders. What is each customer’s order history and order value? | `clv_forecasting.ipynb` |
| RFM segmentation | Computes recency in days, frequency as distinct invoices, and monetary value; uses rule-based quintile segments and a separate K-Means analysis. Which customers are recent, frequent, high spending, or inactive? | `rfm_segmentation.ipynb` |
| Cohort retention | Assigns a customer to their first valid purchase month, counts unique active customers by subsequent calendar month, and divides by initial cohort size. How does repeat activity vary by cohort and elapsed month? | `rfm_segmentation.ipynb` |
| Revenue leakage audit | No dedicated leakage calculation, output, or audit notebook is present. Cancellation and negative-quantity rows exist in the source data, but no breakdown or leakage estimates were produced. | Not implemented |
| CLV forecasting | Fits BG/NBD for expected repeat purchases and Gamma-Gamma for average order value; evaluates 90- and 180-day holdouts and exports final full-history predictions. What future purchases and revenue might known customers generate? | `clv_forecasting.ipynb`, `customer_clv_predictions.xlsx` |
| Interactive BI | Presents overview KPIs, cohort retention, RFM segments, and an assumption-based campaign scenario. | `app.py` |

## Key Business Insights

### RFM Analysis

The rule-based RFM summary contains **5,878 customers** with eligible purchases. R and F and M scores are quintiles; higher recency score indicates a more recent purchase, while higher frequency and monetary scores indicate more orders and spend.

| Rule-based segment | Customers | Customer share | Historical revenue | Revenue share | Avg. invoices/customer | Avg. monetary/customer |
|---|---:|---:|---:|---:|---:|---:|
| Champions | 1,290 | 21.95% | £11,830,969.58 | 68.09% | 17.15 | £9,171.29 |
| Loyal Customers | 984 | 16.74% | £2,942,003.38 | 16.93% | 7.91 | £2,989.84 |
| Potential Loyalists | 876 | 14.90% | £868,093.26 | 5.00% | 2.29 | £990.97 |
| At-Risk / Slipping Away | 198 | 3.37% | £459,111.32 | 2.64% | 2.94 | £2,318.74 |
| Hibernating / Lost | 2,530 | 43.04% | £1,274,626.72 | 7.34% | 1.77 | £503.81 |

- **Revenue is concentrated among Champions:** 21.95% of customers contributed 68.09% of historical revenue. This group also had the highest average frequency and monetary value, making its retention a reasonable business priority.
- **Hibernating / Lost is a large, lower-spend group:** 43.04% of customers contributed 7.34% of revenue and averaged 1.77 invoices. It may be a candidate for measured re-engagement, though the segment label is not proof of permanent churn.
- **At-risk customers have higher past value than the hibernating group:** their average monetary value was £2,318.74 per customer versus £503.81, despite average recency of 395.87 days. This supports reviewing this smaller group for targeted retention opportunities.
- **Potential Loyalists are recent but less frequent:** their average recency was 26.86 days and average frequency 2.29 invoices. Their profile suggests an opportunity to encourage repeat purchase, but these descriptive results do not establish which action would work.

K-Means is a separate segmentation from those rule labels. In the selected four-cluster solution, Cluster 0 had 1,204 customers (20.48%) and 74.00% of revenue, with average frequency 19.21 and average monetary value £10,678.40. Cluster 3 had 1,958 customers (33.31%) but 3.56% of revenue, with average frequency 1.38 and average monetary value £316.09. The profiles again show that historical revenue is concentrated in more active, higher-value customers.

### Cohort and Retention Analysis

Retention counts each customer once per calendar month and divides by the original cohort size. Across 24 cohorts with an observed month 1, median month-one retention was **20.5%**, ranging from **9.2% to 35.3%**. Most customers therefore had no recorded purchase in the following calendar month, while early repeat activity differed across acquisition cohorts.

Median retention was **20.0% at month 3** (22 observed cohorts), **15.5% at month 6** (19 cohorts), and **15.4% at month 12** (13 cohorts). December 2009 was the strongest observed cohort at those ages: 42.5%, 37.7%, and 37.6%, respectively. Recent cohorts have fewer observed months because the transaction history ends in December 2011; blank periods are unobserved, not zero retention. The analysis shows cohort differences but does not explain their causes.

### Revenue Leakage Audit

**No leakage audit results are available.** The cleaning notebook removes five rows with negative unit price and retains negative quantities and cancellation invoices. Customer purchase analyses exclude cancelled invoices and non-positive quantities or prices. No return or cancellation rates, product or country breakdowns, price-bracket comparisons, or leakage estimates were computed. These findings cannot be inferred from the available analysis.

### CLV Forecasting

The CLV holdout evaluation includes **3,321 calibration-observed customers**. Calibration-period Gamma-Gamma predicted average order value had a median of **£408.20**, a mean of **£433.57**, and a maximum of **£8,803.90**. The final full-history export contains CLV forecasts for 5,878 customers. For example, customer 12346 has a predicted £6,003.19 in 90-day revenue and £11,956.56 in 180-day revenue; these are model estimates, not observed future sales.

For calibration customers, the mean predicted purchase count is 0.89 over 90 days and 1.78 over 180 days. The retained notebook outputs do not report summary statistics for the final full-history CLV distribution, so no final CLV mean or median is asserted. Forecast CLV is undiscounted expected revenue, not profit.

## Model Development and Validation

### RFM and K-Means

K-Means uses customer-level recency (days), frequency (distinct invoices), and monetary value (sum of eligible line revenue). The notebook applies `log1p` to reduce skew, then `StandardScaler`. It evaluates K=2 through K=10 using `random_state=42`, `n_init=10`, the elbow/inertia method, and silhouette scores sampled reproducibly from up to 10,000 customers.

The selected **K=4** balances separation with interpretable profiles; it was not the maximum-silhouette choice. Its sampled silhouette score is **0.366353**. K=2 scored 0.438543, the highest among tested candidates. Rule-based quintile segments are a separate method.

### CLV Models and Holdout Design

- **BG/NBD** estimates expected repeat-purchase counts from calibration frequency, recency, and customer age `T`.
- **Gamma-Gamma** estimates average order value for eligible repeat buyers. The model assumes frequency and monetary value are independent; the calibration correlation was 0.1935, so independence is an approximation. Customers without repeat orders receive the eligible repeat-buyer population’s average monetary value as a fallback.
- Calibration covers 1 December 2009–1 September 2010. Holdouts cover 2 September–30 November 2010 (90 days) and 2 September 2010–28 February 2011 (180 days). Evaluation uses the same 3,321 calibration customers; holdout orders are excluded from fitting.
- Purchase metrics compare predicted and actual invoice counts. Revenue metrics compare predicted revenue (expected purchases × expected average order value) with actual holdout order value. After validation, final models are refit on eligible history through 9 December 2011 12:50.

| Model / Evaluation | Metric | Actual Result |
|---|---|---:|
| K-Means, selected K=4 (sample up to 10,000) | Silhouette Score | 0.366353 |
| Purchase-count forecast, 90-day holdout | MAE | 1.089606 purchases |
| Purchase-count forecast, 90-day holdout | RMSE | 2.369885 purchases |
| Purchase-count forecast, 180-day holdout | MAE | 1.587887 purchases |
| Purchase-count forecast, 180-day holdout | RMSE | 3.384724 purchases |
| Revenue forecast, 90-day holdout | MAE | £518.514157 |
| Revenue forecast, 90-day holdout | RMSE | £1,829.259421 |
| Revenue forecast, 180-day holdout | MAE | £783.062917 |
| Revenue forecast, 180-day holdout | RMSE | £2,826.448799 |

Mean forecast errors were negative at both horizons, indicating aggregate underprediction on this holdout. These are holdout results, not training metrics. They are reported in `clv_forecasting.ipynb` and exported to the `Validation_Metrics` sheet in `customer_clv_predictions.xlsx`.

## Interactive Dashboard

The Streamlit app reads `online_retail_II_clean.xlsx` and reads `customer_clv_predictions.xlsx` for the overview’s average 90-day CLV KPI.

1. **Executive Overview** — KPI cards show historical revenue, active customers, repeat-purchase rate, and average 90-day CLV; a Plotly line chart shows monthly revenue.
2. **Cohort & Retention Explorer** — Select cohort months, inspect a retention heatmap and cohort sizes, and view observed retention and drop-off summaries. Future unobserved periods remain gaps.
3. **RFM Segment Explorer** — Filter rule-based segments, explore a customer scatter plot, review segment counts and historical revenue, and view selected customer rows. Download CSVs for selected customers or at-risk/high-value customers.
4. **Campaign ROI Simulator** — Choose an RFM segment and set discount, assumed conversion lift, and revenue per additional conversion. The app displays projected conversion count, revenue, discount cost, net revenue, ROI, and a chart.

Campaign outputs are hypothetical projections; the conversion lift is a user assumption. Revenue per conversion defaults to the segment’s historical average monetary value. The implemented calculation subtracts discount cost once to get “revenue after discount,” then subtracts that same cost again for “projected net revenue”; ROI subtracts campaign cost (the discount cost) from that net amount. It omits advertising, delivery, and operating costs. These outputs should be treated as the simulator’s arithmetic, not as verified campaign results or a validated accounting definition of ROI.

## Technologies Used

| Technology | Role in this project |
|---|---|
| Python, Jupyter | Analysis notebooks and application |
| Pandas, NumPy | Data preparation, aggregation, and numerical operations |
| Matplotlib, Seaborn | Notebook visualizations |
| Plotly | Interactive dashboard charts |
| Streamlit | Dashboard interface and controls |
| Scikit-learn | K-Means, scaling, silhouette evaluation, and error metrics |
| SciPy | Scientific computing dependency included for the analysis environment and `lifetimes` modeling stack |
| `lifetimes` | BG/NBD and Gamma-Gamma models |
| openpyxl, python-calamine | Excel writing and dashboard workbook reading |

Dependencies are listed in [`requirements.txt`](requirements.txt).

## Project Structure

```text
project/
├── app.py
├── README.md
├── LICENSE
├── requirements.txt
├── data_cleaning.ipynb
├── rfm_segmentation.ipynb
├── clv_forecasting.ipynb
├── online_retail_II.xlsx
├── online_retail_II_clean.xlsx
└── customer_clv_predictions.xlsx
```

The screenshot paths documented above are future additions; the screenshot directory and files are not currently present.

## Installation and Setup

The inspected project directory does not contain Git remote metadata. Replace `<repository-url>` and `<repository-folder>` with your repository’s actual GitHub URL and folder name.

```bash
git clone https://github.com/mahadsarfrazbutt/uk-online-retail-data-analysis_AlchemistDigitalSolution
cd main
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the dashboard and notebook dependencies:

```bash
python -m pip install -r requirements.txt
```

Keep `online_retail_II_clean.xlsx` and `customer_clv_predictions.xlsx` in the same directory as `app.py`. Both workbooks are currently included. If they are unavailable in another copy of the repository, download the original workbook from [UCI](https://archive.ics.uci.edu/dataset/502/online+retail+ii), run `data_cleaning.ipynb` to create the cleaned workbook, and run `clv_forecasting.ipynb` to create the prediction export. The app currently uses a fixed local Windows directory in `app.py`; users on another machine will need to adjust that project path before running the dashboard.

Start Streamlit from the project root:

```bash
streamlit run app.py
```

## Usage

- Open the dashboard tabs to switch between overview, cohort retention, RFM segments, and campaign simulation.
- Use cohort and segment multiselect controls to focus the corresponding views.
- Use the RFM CSV download buttons to export selected customers or the at-risk/high-value list.
- In the campaign tab, choose a segment and adjust discount, assumed conversion lift, and revenue per converted customer. Treat all results as hypothetical and account for the calculation limitations described above.

## Limitations and Future Improvements

- The data covers one retailer from 2009–2011 and may not represent current retail behavior or another business.
- Transaction inactivity is a behavioral signal, not proof that a customer has permanently churned.
- BG/NBD and Gamma-Gamma rely on modeling assumptions. Validation covers one chronological holdout and can be affected by unusually large orders.
- CLV forecasts are undiscounted expected revenue, not profit, margin, or discounted cash flow.
- Campaign conversion lift is assumed, and the simulator excludes non-discount costs. Its current net revenue arithmetic subtracts discount cost twice as described above.
- Revenue leakage analysis by cancellation, return, product, price bracket, or country has not been implemented.
- The app’s fixed local Windows data path limits portability. A configurable path and a verified cloud deployment would improve access.

## Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make and document your changes.
4. Submit a pull request with a clear description.

## Acknowledgements and References

- Dataset: [UCI Machine Learning Repository — Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- [Pandas documentation](https://pandas.pydata.org/docs/)
- [Scikit-learn documentation](https://scikit-learn.org/stable/)
- [SciPy documentation](https://docs.scipy.org/doc/scipy/)
- [Streamlit documentation](https://docs.streamlit.io/)
- [Plotly Python documentation](https://plotly.com/python/)
- [`lifetimes` project documentation and source](https://github.com/CamDavidsonPilon/lifetimes)

## Author

- **Name:** Mahad Sarfraz

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
