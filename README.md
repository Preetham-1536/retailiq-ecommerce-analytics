# E-Commerce Sales & Customer Intelligence Analytics

## Project Overview

An end-to-end data analytics project designed to analyze e-commerce sales performance, customer purchasing behaviour, geographic sales distribution, and customer segmentation using real-world transactional data.

## Project Objectives

- Analyze sales trends and key business performance indicators.
- Identify high-performing products and countries.
- Understand customer purchasing behaviour.
- Segment customers using RFM analysis.
- Develop an interactive Power BI dashboard.
- Generate actionable business recommendations.

## Tools & Technologies

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- SQL and SQLite
- Microsoft Power BI
- DAX
- VS Code
- GitHub

## Dataset

**Source:** UCI Machine Learning Repository – Online Retail Dataset

https://archive.ics.uci.edu/dataset/352/online+retail

**Dataset Period:** December 2010 – December 2011

| Metric | Value |
|---|---:|
| Original Records | 541,909 |
| Cleaned Records | 392,692 |
| Removed Records | 149,217 |
| Total Customers | 4,338 |
| Total Orders | 18,532 |
| Total Countries | 37 |

## Project Workflow

1. Dataset Collection
2. Data Cleaning and Preprocessing
3. Exploratory Data Analysis
4. SQL Database Creation
5. SQL Business Analysis
6. RFM Customer Segmentation
7. Power BI Dashboard Development
8. Business Insights and Recommendations

## Key Performance Indicators

| KPI | Value |
|---|---:|
| Total Sales | £8,887,208.89 |
| Average Order Value | £479.56 |
| UK Sales | £7.29M |
| International Sales | £1.60M |
| Repeat Customers | 2,845 |
| One-Time Customers | 1,493 |
| Repeat Customer Rate | 65.58% |
| Champion Customers | 911 |
| At Risk Customers | 817 |

## RFM Customer Segmentation

Customers were classified using Recency, Frequency, and Monetary analysis.

| Customer Segment | Customers |
|---|---:|
| Champions | 911 |
| Hibernating | 910 |
| At Risk | 817 |
| Regular Customers | 599 |
| Potential Loyalists | 484 |
| Loyal Customers | 381 |
| New Customers | 236 |

## Power BI Dashboard

The interactive dashboard contains three report pages.

### 1. Sales Overview

- Total Sales
- Total Orders
- Total Customers
- Total Records
- Average Order Value
- Monthly Sales Trend
- Top 10 Items by Sales

### 2. Country Sales Analysis

- Total Countries
- UK Sales
- International Sales
- Top 10 Countries by Sales
- International Sales Excluding UK

### 3. Customer Segmentation & Behaviour Analysis

- Customer Segmentation
- Sales by Customer Segment
- Champion Customers
- At Risk Customers
- Repeat Customer Rate
- Interactive Customer Segment Filter

## Key Business Insights

- The United Kingdom contributes approximately 82% of analyzed sales.
- November 2011 recorded the highest monthly sales.
- The Netherlands is the highest-performing international market outside the UK.
- Champion customers generate approximately 64% of analyzed sales.
- 65.58% of customers placed more than one order during the observed period.
- 817 customers were classified as At Risk through RFM analysis.

## Business Recommendations

- Develop personalized loyalty programs for Champion customers.
- Launch targeted re-engagement campaigns for At Risk customers.
- Explore growth opportunities in international markets.
- Prepare inventory and marketing campaigns ahead of peak sales periods.
- Encourage first-time customers to make repeat purchases.

## Project Structure

- `data/` — Raw and processed datasets and SQLite database
- `src/` — Python scripts for cleaning and analysis
- `sql/` — SQL business analysis queries
- `outputs/` — Generated charts and analytical results
- `dashboard/` — Power BI dashboard
- `requirements.txt` — Python dependencies
- `README.md` — Project documentation

## Limitations

- Sales represent cleaned positive transactions rather than net revenue after returns.
- Transactions with missing customer IDs, cancellations, and invalid values were excluded.
- December 2011 contains partial-month data.
- Profit analysis is not included because product cost information is unavailable.
- Repeat customer rate represents repeat purchasing behaviour, not cohort-based retention.

## Conclusion

This project demonstrates an end-to-end data analytics workflow combining Python, SQL, RFM customer segmentation, and interactive Power BI reporting to transform raw transactional data into meaningful business insights and data-driven recommendations.
## Dashboard Screenshots

### 1. Sales Overview

![Sales Overview](dashboard/screenshots/sales_overview.png)

### 2. Country Sales Analysis

![Country Sales Analysis](dashboard/screenshots/country_analysis.png)

### 3. Customer Segmentation & Behaviour Analysis

![Customer Analysis](dashboard/screenshots/customer_analysis.png)

## Dataset Attribution

- Dataset: Online Retail
- Author: Daqing Chen (2015)
- Source: UCI Machine Learning Repository
- DOI: https://doi.org/10.24432/C5BW33
- License: Creative Commons Attribution 4.0 International
- License URL: https://creativecommons.org/licenses/by/4.0/

The original dataset was cleaned, transformed, and
analyzed for this educational portfolio project.

Original records: 541,909
Cleaned records: 392,692

## Live Application

[Launch RetailIQ Dashboard](https://retailiq-ecommerce-analytics.streamlit.app)

RetailIQ is an interactive E-Commerce Intelligence Platform
featuring sales analytics, geographic analysis, RFM customer
segmentation, dynamic filters, and downloadable reports.

![Deployment](https://img.shields.io/badge/Deployment-Live-brightgreen)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Power BI](https://img.shields.io/badge/PowerBI-Analytics-yellow)
![SQL](https://img.shields.io/badge/SQL-SQLite-blue)