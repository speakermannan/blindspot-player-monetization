"""
rule_engine.py - Dynamic Rule Engine for NEXUS

This module provides a flexible, non-deterministic rule engine that allows
game developers to create custom rules without modifying code.

Features:
- Dynamic rule creation with multiple conditions
- Custom actions (discounts, bundles, messages)
- Priority-based rule evaluation
- Confidence scoring based on condition strength
- Rule persistence to JSON
"""

import json
import os
import pandas as pd
from datetime import datetime
from typing import Any


# ============================================================
# DEFAULT RULES (Starting Template)
# ============================================================

DEFAULT_RULES = [
    {
        "id": "rule_001",
        "name": "Lapsed Player Discount",
        "description": "Offer discount to engaged players who haven't purchased recently",
        "priority": 1,
        "enabled": True,
        "conditions": [
            {"field": "last_purchase_days_ago", "operator": ">=", "value": 14},
            {"field": "sessions_last_7_days", "operator": ">=", "value": 3}
        ],
        "condition_logic": "AND",
        "action": {
            "type": "discount",
            "recommendation": "Offer Discount",
            "discount_percent": 10,
            "message": "Welcome back! Here's {discount}% off your next purchase.",
            "badge_color": "cyan"
        },
        "confidence_rules": {
            "high": {"last_purchase_days_ago": ">=21", "sessions_last_7_days": ">=5"},
            "medium": {"last_purchase_days_ago": ">=14", "sessions_last_7_days": ">=3"}
        }
    },
    {
        "id": "rule_002",
        "name": "Premium Whale Bundle",
        "description": "Exclusive bundles for top spending players",
        "priority": 2,
        "enabled": True,
        "conditions": [
            {"field": "spend_percentile", "operator": ">=", "value": 95}
        ],
        "condition_logic": "AND",
        "action": {
            "type": "premium_bundle",
            "recommendation": "Premium Bundle",
            "discount_percent": 0,
            "message": "Exclusive VIP bundle unlocked! Premium content awaits.",
            "badge_color": "magenta"
        },
        "confidence_rules": {
            "high": {"spend_percentile": ">=95"}
        }
    },
    {
        "id": "rule_003",
        "name": "New Player Welcome",
        "description": "Welcome offer for new players with low spend",
        "priority": 3,
        "enabled": True,
        "conditions": [
            {"field": "total_spend", "operator": "<", "value": 10},
            {"field": "sessions_last_7_days", "operator": ">=", "value": 5}
        ],
        "condition_logic": "AND",
        "action": {
            "type": "starter_pack",
            "recommendation": "Starter Pack Offer",
            "discount_percent": 25,
            "message": "New player special! Get {discount}% off your first bundle.",
            "badge_color": "green"
        },
        "confidence_rules": {
            "high": {"sessions_last_7_days": ">=7"},
            "medium": {"sessions_last_7_days": ">=5"}
        }
    }
]


# ============================================================
# RULE STORAGE
# ============================================================

RULES_FILE = "./custom_rules.json"


def load_rules() -> list:
    """Load rules from JSON file, or return defaults if not exists."""
    if os.path.exists(RULES_FILE):
        try:
            with open(RULES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return DEFAULT_RULES.copy()
    return DEFAULT_RULES.copy()


def save_rules(rules: list) -> bool:
    """Save rules to JSON file."""
    try:
        with open(RULES_FILE, 'w', encoding='utf-8') as f:
            json.dump(rules, f, indent=2, ensure_ascii=False)
        return True
    except IOError:
        return False


def reset_to_defaults() -> list:
    """Reset rules to default configuration."""
    save_rules(DEFAULT_RULES)
    return DEFAULT_RULES.copy()


# ============================================================
# CONDITION EVALUATION
# ============================================================

OPERATORS = {
    ">=": lambda a, b: a >= b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    "<": lambda a, b: a < b,
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    "contains": lambda a, b: str(b).lower() in str(a).lower(),
    "in_range": lambda a, b: b[0] <= a <= b[1] if isinstance(b, list) else False
}


def evaluate_condition(row: pd.Series, condition: dict) -> bool:
    """
    Evaluate a single condition against a player row.

    Args:
        row: Player data row
        condition: Dict with field, operator, value

    Returns:
        Boolean result of condition evaluation
    """
    field = condition.get('field')
    operator = condition.get('operator')
    value = condition.get('value')

    if field not in row.index:
        return False

    player_value = row[field]

    if operator in OPERATORS:
        try:
            return OPERATORS[operator](player_value, value)
        except (TypeError, ValueError):
            return False

    return False


def evaluate_rule(row: pd.Series, rule: dict) -> bool:
    """
    Evaluate all conditions of a rule against a player.

    Args:
        row: Player data row
        rule: Rule configuration dict

    Returns:
        Boolean - True if rule matches
    """
    if not rule.get('enabled', True):
        return False

    conditions = rule.get('conditions', [])
    logic = rule.get('condition_logic', 'AND')

    if not conditions:
        return False

    results = [evaluate_condition(row, cond) for cond in conditions]

    if logic == 'AND':
        return all(results)
    elif logic == 'OR':
        return any(results)
    else:
        return all(results)


# ============================================================
# CONFIDENCE CALCULATION
# ============================================================

def parse_confidence_condition(condition_str: str) -> tuple:
    """Parse a confidence condition string like '>=21' into (operator, value)."""
    for op in ['>=', '<=', '>', '<', '==', '!=']:
        if condition_str.startswith(op):
            try:
                value = float(condition_str[len(op):])
                return op, value
            except ValueError:
                pass
    return None, None


def calculate_confidence(row: pd.Series, rule: dict) -> str:
    """
    Calculate confidence level based on rule's confidence_rules.

    Args:
        row: Player data row
        rule: Rule configuration with confidence_rules

    Returns:
        Confidence string: "High", "Medium", or "Low"
    """
    confidence_rules = rule.get('confidence_rules', {})

    # Check high confidence conditions
    high_conditions = confidence_rules.get('high', {})
    if high_conditions:
        all_high = True
        for field, condition_str in high_conditions.items():
            if field in row.index:
                op, value = parse_confidence_condition(condition_str)
                if op and not OPERATORS.get(op, lambda a, b: False)(row[field], value):
                    all_high = False
                    break
            else:
                all_high = False
                break
        if all_high:
            return "High"

    # Check medium confidence conditions
    medium_conditions = confidence_rules.get('medium', {})
    if medium_conditions:
        all_medium = True
        for field, condition_str in medium_conditions.items():
            if field in row.index:
                op, value = parse_confidence_condition(condition_str)
                if op and not OPERATORS.get(op, lambda a, b: False)(row[field], value):
                    all_medium = False
                    break
            else:
                all_medium = False
                break
        if all_medium:
            return "Medium"

    return "Low"


# ============================================================
# MESSAGE TEMPLATING
# ============================================================

def format_message(template: str, row: pd.Series, action: dict) -> str:
    """
    Format a message template with player data and action variables.

    Supported variables:
    - {player_id}
    - {total_spend}
    - {discount}
    - {sessions}
    - {days_since_purchase}
    """
    try:
        return template.format(
            player_id=row.get('player_id', 'Player'),
            total_spend=row.get('total_spend', 0),
            discount=action.get('discount_percent', 0),
            sessions=row.get('sessions_last_7_days', 0),
            days_since_purchase=row.get('last_purchase_days_ago', 0)
        )
    except (KeyError, ValueError):
        return template


# ============================================================
# MAIN ANALYSIS ENGINE
# ============================================================

def calculate_spend_percentile(player_spend: float, all_spends: pd.Series) -> float:
    """Calculate what percentile a player's spend falls into."""
    players_below = (all_spends < player_spend).sum()
    total_players = len(all_spends)
    return (players_below / total_players) * 100 if total_players > 0 else 0


def analyze_player_dynamic(row: pd.Series, rules: list) -> dict:
    """
    Analyze a single player using dynamic rules.

    Rules are evaluated in priority order (lower number = higher priority).
    First matching rule wins.

    Args:
        row: Player data row (should include spend_percentile)
        rules: List of rule configurations

    Returns:
        Dict with recommendation, confidence, message, action details
    """
    # Sort rules by priority
    sorted_rules = sorted(
        [r for r in rules if r.get('enabled', True)],
        key=lambda x: x.get('priority', 999)
    )

    # Find first matching rule
    for rule in sorted_rules:
        if evaluate_rule(row, rule):
            action = rule.get('action', {})
            confidence = calculate_confidence(row, rule)
            message = format_message(
                action.get('message', 'No message configured'),
                row,
                action
            )

            return {
                'matched_rule': rule.get('name', 'Unknown Rule'),
                'rule_id': rule.get('id', ''),
                'recommendation': action.get('recommendation', 'Custom Action'),
                'action_type': action.get('type', 'custom'),
                'discount_percent': action.get('discount_percent', 0),
                'message': message,
                'confidence': confidence,
                'badge_color': action.get('badge_color', 'cyan'),
                'spend_percentile': row.get('spend_percentile', 0)
            }

    # No rule matched - default action
    return {
        'matched_rule': 'No Match',
        'rule_id': None,
        'recommendation': 'No Action',
        'action_type': 'none',
        'discount_percent': 0,
        'message': 'Player does not match any active rules. Continue monitoring.',
        'confidence': 'Low',
        'badge_color': 'gray',
        'spend_percentile': row.get('spend_percentile', 0)
    }


def analyze_dataframe_dynamic(df: pd.DataFrame, rules: list = None) -> pd.DataFrame:
    """
    Analyze all players using dynamic rules.

    Args:
        df: DataFrame with player data
        rules: Optional list of rules (loads from file if not provided)

    Returns:
        DataFrame with added recommendation columns
    """
    if rules is None:
        rules = load_rules()

    # Calculate spend percentiles for all players
    df = df.copy()
    all_spends = df['total_spend']
    df['spend_percentile'] = df['total_spend'].apply(
        lambda x: calculate_spend_percentile(x, all_spends)
    )

    # Analyze each player
    results = df.apply(lambda row: analyze_player_dynamic(row, rules), axis=1)

    # Extract results into columns
    df['matched_rule'] = results.apply(lambda x: x['matched_rule'])
    df['rule_id'] = results.apply(lambda x: x['rule_id'])
    df['recommendation'] = results.apply(lambda x: x['recommendation'])
    df['action_type'] = results.apply(lambda x: x['action_type'])
    df['discount_percent'] = results.apply(lambda x: x['discount_percent'])
    df['message'] = results.apply(lambda x: x['message'])
    df['confidence'] = results.apply(lambda x: x['confidence'])
    df['badge_color'] = results.apply(lambda x: x['badge_color'])

    return df


def get_recommendation_summary_dynamic(df: pd.DataFrame) -> dict:
    """Generate summary of recommendations from dynamic analysis."""
    summary = df['recommendation'].value_counts().to_dict()
    return summary


def write_audit_log_dynamic(filename: str, df: pd.DataFrame, rules: list,
                            log_path: str = "./audit_log.jsonl"):
    """Write audit log entry for dynamic analysis."""
    summary = get_recommendation_summary_dynamic(df)
    confidence_dist = df['confidence'].value_counts().to_dict()
    rules_matched = df['matched_rule'].value_counts().to_dict()

    audit_entry = {
        'timestamp': datetime.now().isoformat(),
        'filename': filename,
        'total_rows': len(df),
        'rules_used': len([r for r in rules if r.get('enabled', True)]),
        'recommendation_summary': summary,
        'rules_matched': rules_matched,
        'confidence_distribution': confidence_dist,
        'explanation': f"Analyzed {len(df)} players with {len(rules)} active rules."
    }

    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(audit_entry) + '\n')

    return audit_entry


# ============================================================
# RULE BUILDER HELPERS
# ============================================================

def create_new_rule(name: str, description: str, priority: int,
                    conditions: list, condition_logic: str,
                    action: dict, confidence_rules: dict = None) -> dict:
    """
    Create a new rule configuration.

    Args:
        name: Human-readable rule name
        description: What this rule does
        priority: Evaluation priority (1 = highest)
        conditions: List of condition dicts
        condition_logic: "AND" or "OR"
        action: Action configuration dict
        confidence_rules: Optional confidence calculation rules

    Returns:
        Complete rule configuration dict
    """
    rule_id = f"rule_{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "id": rule_id,
        "name": name,
        "description": description,
        "priority": priority,
        "enabled": True,
        "conditions": conditions,
        "condition_logic": condition_logic,
        "action": action,
        "confidence_rules": confidence_rules or {}
    }


def get_available_fields() -> list:
    """Return list of available fields for conditions."""
    return [
        {"field": "last_purchase_days_ago", "label": "Days Since Last Purchase", "type": "int"},
        {"field": "total_spend", "label": "Total Spend ($)", "type": "float"},
        {"field": "sessions_last_7_days", "label": "Sessions (Last 7 Days)", "type": "int"},
        {"field": "spend_percentile", "label": "Spend Percentile", "type": "float"}
    ]


def get_available_operators() -> list:
    """Return list of available operators."""
    return [
        {"op": ">=", "label": "Greater than or equal to"},
        {"op": "<=", "label": "Less than or equal to"},
        {"op": ">", "label": "Greater than"},
        {"op": "<", "label": "Less than"},
        {"op": "==", "label": "Equals"},
        {"op": "!=", "label": "Not equals"}
    ]


def get_action_types() -> list:
    """Return list of available action types."""
    return [
        {"type": "discount", "label": "Discount Offer", "color": "cyan"},
        {"type": "premium_bundle", "label": "Premium Bundle", "color": "magenta"},
        {"type": "starter_pack", "label": "Starter Pack", "color": "green"},
        {"type": "loyalty_reward", "label": "Loyalty Reward", "color": "yellow"},
        {"type": "flash_sale", "label": "Flash Sale", "color": "orange"},
        {"type": "vip_access", "label": "VIP Access", "color": "purple"},
        {"type": "custom", "label": "Custom Action", "color": "cyan"}
    ]


def get_badge_colors() -> list:
    """Return available badge colors."""
    return ["cyan", "magenta", "green", "yellow", "orange", "purple", "gray"]
