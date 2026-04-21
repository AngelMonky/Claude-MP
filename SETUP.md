# Setup Instructions

## Quick Start

### 1. Clone and Enter Repository
```bash
cd /path/to/claude-mp
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Prepare Your Data

#### Step A: Export Home Wizard Data
- Log into Home Wizard
- Export your energy usage data (typically daily readings)
- Save as CSV format with columns: `date`, `usage_kwh`
- Place in `data/usage/energy_usage.csv`

Example format:
```csv
date,usage_kwh
2023-01-01,25.3
2023-01-02,24.8
```

#### Step B: Obtain Historical Pricing Data

**Option 1: Fixed Pricing (Recommended for baseline)**
- Contact your utility provider for historical rate information
- Create `data/rates/fixed_rates.csv` with monthly rates
- Columns: `date`, `rate_per_kwh`, `provider`

**Option 2: Dynamic Pricing Data**
For real-time pricing comparison, get data from your regional ISO:
- **Texas (ERCOT)**: https://www.ercot.com/
- **New England (ISO-NE)**: https://www.iso-ne.com/
- **California (CAISO)**: http://www.caiso.com/
- **Midwest (MISO)**: https://www.misoenergy.org/
- **Other regions**: Check your local ISO website

Create `data/rates/dynamic_rates.csv` with hourly rates:
```csv
date,hour,rate_per_kwh
2023-01-01,0,0.085
2023-01-01,1,0.080
```

### 5. Update Configuration
Edit `config.json`:
```json
{
  "analysis": {
    "location": "Your State",
    "provider": "Your Utility Company",
    "timezone": "America/Chicago",
    "analysis_start_date": "2023-01-01",
    "analysis_end_date": "2024-01-01"
  },
  "fixed_pricing": {
    "rate_per_kwh": 0.12
  }
}
```

### 6. Run Analysis
```bash
python analysis/energy_analysis.py
```

### 7. Check Results
- JSON report: `results/comparison_report.json`
- Charts: `results/charts/`

## Data Source Examples

### Home Wizard Export
1. Login to Home Wizard account
2. Go to Analytics or Export section
3. Select date range (past 12 months)
4. Export as CSV
5. Ensure columns are: `date`, `usage_kwh`

### Historical Electricity Rates

**ERCOT (Texas)**
- Access: https://www.ercot.com/market-data/
- Data: Locational Marginal Pricing (LMP)
- Granularity: Hourly

**ISO-NE (New England)**
- Access: https://www.iso-ne.com/isoexpress/
- Data: Real-time and day-ahead prices
- Granularity: Hourly

**CAISO (California)**
- Access: http://www.caiso.com/MarketData
- Data: Market prices
- Granularity: Hourly

**Utility Company Direct**
- Call or email your utility
- Request historical rate schedule
- Many have online archives

## Troubleshooting

### FileNotFoundError: data files not found
- Ensure you've placed `energy_usage.csv` in `data/usage/`
- Check file names match exactly in config.json

### Missing hour data for dynamic rates
- Analysis will use daily average rates
- Consider getting hourly data for more accurate comparison

### Timezone Issues
- Update timezone in config.json
- Ensures correct hour alignment if using hourly data

### Rate data structure mismatch
- Verify CSV column names match exactly
- Remove extra whitespace in headers
- Use dates in YYYY-MM-DD format

## Next Steps

1. Run the analysis
2. Review `results/comparison_report.json` for findings
3. Check charts in `results/charts/`
4. Evaluate if dynamic pricing switch is worthwhile
5. Contact your utility to inquire about dynamic pricing options
