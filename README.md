# Home Energy Pricing Analysis

Analysis tool to compare actual energy costs under fixed pricing vs. dynamic/real-time pricing models.

## Overview

This project helps homeowners determine whether switching to dynamic energy pricing would have been financially beneficial over the past year by:
- Analyzing historical home energy usage data
- Comparing costs under fixed pricing plans
- Calculating costs under historical dynamic pricing rates
- Providing detailed cost breakdowns and visualizations

## Quick Start (iPhone & Web)

**No installation needed!** Open `web/index.html` in any browser on any device (iPhone, Android, Desktop).

1. Upload your Home Wizard CSV file
2. Adjust the fixed rate (€/kWh)
3. Click "Analyze Data"
4. Get instant results

## Setup (Desktop Python Version)

### 1. Prepare Your Data

Place your energy usage data in `data/usage/`:
- Export your Home Wizard data as CSV format
- Required columns: `date`, `usage_kwh` (or similar)
- File naming: `energy_usage.csv`

### 2. Add Pricing Data

Place historical electricity rates in `data/rates/`:
- CSV files with historical pricing for your region
- Required columns: `date`, `rate_per_kwh` for fixed rates
- For dynamic pricing: `date`, `hour`, `rate_per_kwh`

### 3. Configuration

Edit `config.json` with your details:
```json
{
  "location": "Your State/Region",
  "provider": "Your Utility Company",
  "fixed_rate_per_kwh": 0.12,
  "timezone": "America/Chicago",
  "currency": "USD"
}
```

### 4. Run Analysis

```bash
pip install -r requirements.txt
python analysis/energy_analysis.py
```

## Output

Results are saved to `results/`:
- `comparison_report.json` - Detailed cost comparison
- `cost_breakdown.csv` - Monthly/daily breakdown
- `usage_analysis.csv` - Usage patterns
- Charts and visualizations (PNG/HTML)

## File Structure

```
.
├── README.md
├── config.json
├── requirements.txt
├── data/
│   ├── usage/
│   │   └── energy_usage.csv (your usage data)
│   └── rates/
│       ├── fixed_rates.csv
│       └── dynamic_rates.csv
├── analysis/
│   └── energy_analysis.py
└── results/
    ├── comparison_report.json
    ├── cost_breakdown.csv
    └── visualizations/
```

## Features

- **Usage Analysis**: Peak hour detection, seasonal patterns
- **Cost Comparison**: Fixed vs dynamic pricing scenarios
- **Savings Calculation**: Potential savings with dynamic pricing
- **Visualization**: Charts showing usage patterns and cost differences
- **Monthly Breakdown**: Detailed month-by-month comparison

## Requirements

- Python 3.8+
- pandas, numpy, matplotlib
- (See requirements.txt for full list)

## Example Workflow

1. Export energy data from Home Wizard → `data/usage/`
2. Download historical rates for your region → `data/rates/`
3. Update `config.json` with your information
4. Run `python analysis/energy_analysis.py`
5. Check `results/` for analysis output
