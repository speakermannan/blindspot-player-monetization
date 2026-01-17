# Data Schema

This document describes the required CSV format for Mini Agent.

## Required Columns

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `player_id` | string | Unique identifier for the player |
| `last_purchase_days_ago` | integer | Number of days since the player's last purchase |
| `total_spend` | float | Total amount spent by the player (in dollars) |
| `sessions_last_7_days` | integer | Number of game sessions in the last 7 days |

## Example Data

```csv
player_id,last_purchase_days_ago,total_spend,sessions_last_7_days
player_001,25,45.99,6
player_002,7,120.50,4
player_003,30,22.00,5
```

## Data Guidelines

1. **player_id**: Can be any string format (UUID, incrementing ID, username, etc.)
2. **last_purchase_days_ago**: Should be 0 or positive integer
3. **total_spend**: Should be 0.00 or positive float (currency amount)
4. **sessions_last_7_days**: Should be 0 or positive integer

## Output Columns

After analysis, the following columns are added:

| Column Name | Description |
|-------------|-------------|
| `recommendation` | One of: "Offer 10% discount", "Premium bundle, no discount", "No action" |
| `confidence` | "High", "Medium", or "Low" |
| `explanation` | Human-readable reason for the recommendation |
| `spend_percentile` | Player's spending percentile (0-100) |
