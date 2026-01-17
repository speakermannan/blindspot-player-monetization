# Mini Agent - Player Monetization Recommendations

A simple MVP that analyzes player data and generates monetization recommendations with confidence scores.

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
| `agent_logic.py` | Decision rules and confidence scoring |
| `sample.csv` | Example player data (20 players) |
| `data_schema.md` | Required CSV columns documentation |
| `requirements.txt` | Python dependencies |
| `audit_log.jsonl` | Generated audit log (created on first run) |

## Decision Rules

| Rule | Condition | Recommendation |
|------|-----------|----------------|
| 1 | `last_purchase_days_ago >= 14` AND `sessions_last_7_days >= 3` | Offer 10% discount |
| 2 | `total_spend` in top 5% | Premium bundle, no discount |
| Default | Otherwise | No action |

## Confidence Levels

- **High**: Strong rule match (e.g., last_purchase >= 21 days AND sessions >= 5)
- **Medium**: Barely meets threshold
- **Low**: No clear signal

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

## Audit Log Format

Each analysis run appends a JSON line to `audit_log.jsonl`:

```json
{
  "timestamp": "2024-01-15T10:30:00.000000",
  "filename": "sample.csv",
  "total_rows": 20,
  "recommendation_summary": {
    "Offer 10% discount": 8,
    "Premium bundle, no discount": 1,
    "No action": 11
  },
  "confidence_distribution": {"High": 5, "Medium": 4, "Low": 11},
  "explanation": "Analyzed 20 players. 8 recommended for discount..."
}
```
