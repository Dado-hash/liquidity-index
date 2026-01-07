# USD Liquidity Scorecard Tracker

This project replicates the **USD Liquidity Scorecard**, a macroeconomic analysis framework used to monitor the health of liquidity in the US financial system and related market stress.

The goal is to determine whether the current environment is favorable for risk-taking (Risk-On) or if liquidity contraction suggests caution (Risk-Off).

## Features

* **Net Liquidity Calculation**: Uses real-time Federal Reserve data.
* **Statistical Analysis (Z-Score)**: Compares current liquidity with the 2-year average.
* **Stress Monitoring**: Calculates historical percentiles for MOVE Index (bond volatility), VIX (equity volatility), and HY OAS (credit spread).
* **Summary Grades**: Assigns grades from **A** to **F** based on current conditions and 60-day trend.

## The Liquidity Formula

The report is based on the Federal Reserve's **Net Liquidity** formula:

```
Net Liquidity = Fed Assets (WALCL) - Reverse Repo (RRPONTSYD) - Treasury General Account (WTREGEN)
```

## Installation

1. **Clone the repository**:
```bash
git clone https://github.com/your-username/liquidity-index.git
cd liquidity-index
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure the API**:
Get a free API Key from [FRED St. Louis](https://fred.stlouisfed.org/docs/api/api_key.html) and create a `.env` file in the project root:
```text
FRED_API_KEY=your_key_here
```

## Interpretation Guide

### [0] Summary Grades

* **Conditions**: Evaluates the "static" state. If liquidity is above average and volatility is low, the grade is high (A/B).
* **Trend**: Evaluates the direction. An **A/B** trend indicates the Fed is injecting liquidity (Easing), a **D/F** trend indicates draining (Tightening).

### [4] Checklist

* **Net Liquidity > 2y avg**: Indicates there is enough "fuel" in the system compared to recent history.
* **VIX/MOVE not in top 30%**: Indicates the market is calm. If ❌ appears, the risk of sudden shocks is elevated.

## Disclaimer

This tool is for informational purposes only and does not constitute financial advice. Data comes from public sources (FRED, Yahoo Finance) and may be subject to delays or revisions.