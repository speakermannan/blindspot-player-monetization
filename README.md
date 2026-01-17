# NEXUS - Player Intelligence Platform

A simple MVP that analyzes player data and generates monetization recommendations with confidence scores.

## Rules Version: v2 (Shadow Mode)

v2 introduces enhanced decision signals and fairness guardrails.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the App

```bash
streamlit run app.py
```

### 3. Use the App

1. Open the URL shown in your terminal (usually `http://localhost:8501`)
2. Upload `sample.csv` (or your own CSV file)
3. Click "Analyze Players"
4. View recommendations and download results

## Files Overview

| File | Description |
|------|-------------|
| `app.py` | Streamlit web interface |
| `rule_engine.py` | v2 decision rules, fairness guardrails, dynamic rule builder |
| `synthetic_data.py` | Generates realistic test data with all v2 columns |
| `sample.csv` | Example player data (50 players with v2 fields) |
| `data_schema.md` | Required CSV columns documentation |
| `requirements.txt` | Python dependencies |
| `audit_log.jsonl` | Generated audit log (created on first run) |

## v2 Data Schema

### Original Columns (Required)
- `player_id` (string)
- `last_purchase_days_ago` (int)
- `total_spend` (float)
- `sessions_last_7_days` (int)

### v2 New Columns
- `country` (string) - e.g., "US", "CA", "UK" (safe granularity)
- `province_or_state` (string) - e.g., "ON", "CA", "TX"
- `local_hour` (int 0-23) - player's local time
- `day_of_week` (int 0-6) - 0=Monday, 6=Sunday
- `is_weekend` (bool)
- `is_holiday` (bool) - simulated holiday flag
- `event_active` (bool) - in-game event running
- `friends_purchased_last_7_days` (int) - social proof signal (0-5)

### Generate New Test Data
```bash
python synthetic_data.py
```

## v2 Decision Rules (Priority Order)

| Priority | Rule | Condition | Decision |
|----------|------|-----------|----------|
| 1 | Premium Protection | `spend_percentile >= 95` (top 5%) | Premium bundle, no discount |
| 2 | Reactivation Discount | `last_purchase_days_ago >= 14` AND `sessions >= 3` | Offer 10% discount |
| 3 | Winback Nudge | `last_purchase_days_ago >= 45` AND `sessions in [1,2]` | Winback message + small bonus |
| 4 | No Action | Default | No action |

### Confidence Levels (v2)

- **High**: Strongly exceeds thresholds (e.g., last_purchase >= 21 AND sessions >= 5)
- **Medium**: Meets base thresholds
- **Low**: No clear signal / default case

### Risk Levels (v2 New)

- **Low**: Safe recommendations (Premium, Discount, No Action)
- **Medium**: Requires monitoring (Winback Nudge)

### Recommended Send Time (v2 New)

The engine now outputs a `recommended_send_time` field:
- "Send now" - if weekend or local_hour in 18-22 (prime engagement)
- "Schedule for 7-10pm local time" - otherwise

**Note:** Send time uses ONLY timing data, NOT location.

## Fairness Guardrails (v2)

Location fields (`country`, `province_or_state`) **CANNOT** be used to determine discount eligibility. This is enforced in code.

- Location may only affect: timing suggestions, currency formatting
- Protected fields that cannot affect discounts: country, province, ZIP, age, birthday, gender
- The engine validates all rules against fairness constraints

## Troubleshooting

### "ModuleNotFoundError: No module named 'streamlit'"

Install dependencies:
```bash
pip install -r requirements.txt
```

### "Invalid CSV: Missing required columns"

Your CSV must have these exact column names:
- `player_id`
- `last_purchase_days_ago`
- `total_spend`
- `sessions_last_7_days`

### App won't start / port in use

Try a different port:
```bash
streamlit run app.py --server.port 8502
```

### Audit log not appearing

The `audit_log.jsonl` file is created in the current working directory when you first click "Analyze Players". Make sure you have write permissions.

## Sample Output

After analysis, each player receives:

```
player_id: player_001
recommendation: Offer 10% discount
confidence: High
explanation: Player hasn't purchased in 25 days but remains engaged with 6 sessions in the last week. A discount may re-activate spending.
```

## Audit Log Format (v2)

Each analysis run appends a JSON line to `audit_log.jsonl`:

```json
{
  "timestamp": "2024-01-15T10:30:00.000000",
  "rules_version": "v2",
  "shadow_mode": true,
  "filename": "sample.csv",
  "total_rows": 50,
  "decision_summary": {
    "Offer 10% discount": 8,
    "Premium bundle, no discount": 2,
    "Winback message + small bonus (no discount)": 3,
    "No action": 37
  },
  "confidence_distribution": {"High": 5, "Medium": 6, "Low": 39},
  "risk_distribution": {"Low": 47, "Medium": 3},
  "rules_matched": {"Reactivation Discount": 8, "Premium Protection": 2, ...},
  "fairness_check": "PASSED - No protected fields used in discount eligibility",
  "explanation": "Analyzed 50 players using rules v2. Shadow mode: ON."
}
```

## How to Verify v2 Works

1. **Run the app:**
   ```bash
   python -m streamlit run app.py
   ```

2. **Generate fresh test data (optional):**
   ```bash
   python synthetic_data.py
   ```

3. **Upload sample.csv** - should see new columns in preview

4. **Run analysis** - check results table for:
   - `decision` column
   - `confidence` column
   - `risk_level` column
   - `recommended_send_time` column
   - `explanation` column

5. **Check audit_log.jsonl** - should contain:
   - `rules_version: "v2"`
   - `shadow_mode: true`
   - `fairness_check: "PASSED"`
