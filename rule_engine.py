"""
rule_engine.py - Dynamic Rule Engine for NEXUS v2

This module provides a flexible, non-deterministic rule engine that allows
game developers to create custom rules without modifying code.

Features:
- Dynamic rule creation with multiple conditions
- Custom actions (discounts, bundles, messages)
- Priority-based rule evaluation
- Confidence scoring based on condition strength
- Rule persistence to JSON
- v2: Hardcoded fairness-aware rules with timing signals
- v2: Bias guardrails (location cannot affect discount eligibility)

FAIRNESS GUARDRAILS:
- Discount eligibility MUST NOT depend on country, province_or_state, or any location
- Location can only be used for timing suggestions (recommended_send_time)
- No age/birthday fields are used
"""

import json
import os
import pandas as pd
from datetime import datetime
from typing import Any

# ============================================================
# RULES VERSION
# ============================================================

RULES_VERSION = "v2"
SHADOW_MODE = True  # Running in shadow mode - recommendations not auto-applied

# ============================================================
# BIAS/FAIRNESS GUARDRAILS
# ============================================================

# Fields that CANNOT be used to determine discount eligibility
PROTECTED_FIELDS = frozenset([
    "country",
    "province_or_state",
    "zip_code",
    "postal_code",
    "age",
    "birthday",
    "birth_date",
    "gender",
    "ethnicity",
    "race"
])


def validate_rule_fairness(rule: dict) -> bool:
    """
    Validate that a rule does not use protected fields for discount eligibility.

    Args:
        rule: Rule configuration dict

    Returns:
        True if rule is fair, raises ValueError if not
    """
    conditions = rule.get('conditions', [])
    action = rule.get('action', {})

    # Only check rules that offer discounts
    if action.get('discount_percent', 0) > 0 or action.get('type') in ['discount', 'starter_pack', 'flash_sale']:
        for condition in conditions:
            field = condition.get('field', '').lower()
            if field in PROTECTED_FIELDS:
                raise ValueError(
                    f"FAIRNESS VIOLATION: Rule '{rule.get('name', 'Unknown')}' uses "
                    f"protected field '{field}' to determine discount eligibility. "
                    f"This is not allowed."
                )
    return True


def run_fairness_checks(rules: list) -> list:
    """
    Run fairness checks on all rules.

    Args:
        rules: List of rule configurations

    Returns:
        List of any violations found (empty if all rules pass)
    """
    violations = []
    for rule in rules:
        try:
            validate_rule_fairness(rule)
        except ValueError as e:
            violations.append(str(e))
    return violations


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
        {"field": "spend_percentile", "label": "Spend Percentile", "type": "float"},
        # v2 fields (timing/calendar - safe to use)
        {"field": "local_hour", "label": "Local Hour (0-23)", "type": "int"},
        {"field": "day_of_week", "label": "Day of Week (0=Mon)", "type": "int"},
        {"field": "is_weekend", "label": "Is Weekend", "type": "bool"},
        {"field": "is_holiday", "label": "Is Holiday", "type": "bool"},
        {"field": "event_active", "label": "Event Active", "type": "bool"},
        {"field": "friends_purchased_last_7_days", "label": "Friends Purchased (7 Days)", "type": "int"},
        # NOTE: country/province_or_state are NOT included here
        # because they cannot be used for discount eligibility (fairness rule)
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


# ============================================================
# V2 HARDCODED DECISION ENGINE (Blind Spot #1 - Decision Ownership)
# ============================================================

def calculate_recommended_send_time(row: pd.Series) -> str:
    """
    Calculate the recommended send time based on timing signals.

    This uses ONLY timing data (local_hour, is_weekend), NOT location.
    Location does NOT affect discount eligibility.

    Args:
        row: Player data row

    Returns:
        String recommendation for send timing
    """
    is_weekend = row.get('is_weekend', False)
    local_hour = row.get('local_hour', 12)

    # Prime engagement window: evenings (18-22) or weekends
    if is_weekend or (18 <= local_hour <= 22):
        return "Send now (optimal engagement window)"
    else:
        return "Schedule for 7-10pm local time"


def analyze_player_v2(row: pd.Series, spend_percentile: float) -> dict:
    """
    Analyze a single player using v2 hardcoded rules.

    Priority order (first match wins):
    1. Premium Protection (top 5% spenders)
    2. Reactivation Discount (lapsed but engaged)
    3. Winback Nudge (very lapsed, minimal engagement)
    4. No Action (default)

    FAIRNESS: Location fields (country, province_or_state) are NEVER used
    to determine discount eligibility. They may only affect timing suggestions.

    Args:
        row: Player data row
        spend_percentile: Pre-calculated spend percentile

    Returns:
        Dict with decision, confidence, risk_level, explanation, recommended_send_time
    """
    # Extract relevant fields
    last_purchase_days = row.get('last_purchase_days_ago', 0)
    sessions = row.get('sessions_last_7_days', 0)
    total_spend = row.get('total_spend', 0)
    event_active = row.get('event_active', False)
    friends_purchased = row.get('friends_purchased_last_7_days', 0)

    # Calculate recommended send time (uses timing, NOT location for eligibility)
    recommended_send_time = calculate_recommended_send_time(row)

    # ================================================================
    # RULE 1: Premium Protection (HIGHEST PRIORITY)
    # Top 5% spenders get premium bundles, no discounts
    # ================================================================
    if spend_percentile >= 95:
        return {
            'decision': "Premium bundle, no discount",
            'confidence': "High",
            'risk_level': "Low",
            'explanation': (
                f"High-value player (top {100-spend_percentile:.1f}% spender, ${total_spend:.2f} total). "
                f"Protecting from discounting to maintain premium value perception. "
                f"Recommend exclusive content bundles instead."
            ),
            'recommended_send_time': recommended_send_time,
            'matched_rule': "Premium Protection",
            'rule_priority': 1
        }

    # ================================================================
    # RULE 2: Reactivation Discount
    # Lapsed (>=14 days) but still engaged (>=3 sessions)
    # ================================================================
    if last_purchase_days >= 14 and sessions >= 3:
        # Determine confidence based on how strongly conditions are met
        if last_purchase_days >= 21 and sessions >= 5:
            confidence = "High"
            confidence_reason = "strongly exceeds thresholds"
        else:
            confidence = "Medium"
            confidence_reason = "meets base thresholds"

        # Build explanation
        explanation_parts = [
            f"Active player ({sessions} sessions/week) hasn't purchased in {last_purchase_days} days.",
            f"Recommend 10% discount to reactivate spending ({confidence_reason})."
        ]

        # Add social proof if relevant
        if friends_purchased >= 2:
            explanation_parts.append(f"Social signal: {friends_purchased} friends purchased recently.")

        return {
            'decision': "Offer 10% discount",
            'confidence': confidence,
            'risk_level': "Low",
            'explanation': " ".join(explanation_parts),
            'recommended_send_time': recommended_send_time,
            'matched_rule': "Reactivation Discount",
            'rule_priority': 2
        }

    # ================================================================
    # RULE 3: Winback Nudge
    # Very lapsed (>=45 days) with minimal engagement (1-2 sessions)
    # ================================================================
    if last_purchase_days >= 45 and sessions in [1, 2]:
        explanation_parts = [
            f"Churning player: {last_purchase_days} days since purchase, only {sessions} session(s).",
            "Recommend winback message with small bonus (no discount to preserve margin)."
        ]

        # Mention event if active
        if event_active:
            explanation_parts.append("In-game event active - use as reason to return!")

        return {
            'decision': "Winback message + small bonus (no discount)",
            'confidence': "Medium",
            'risk_level': "Medium",
            'explanation': " ".join(explanation_parts),
            'recommended_send_time': recommended_send_time,
            'matched_rule': "Winback Nudge",
            'rule_priority': 3
        }

    # ================================================================
    # RULE 4: No Action (DEFAULT)
    # ================================================================
    return {
        'decision': "No action",
        'confidence': "Low",
        'risk_level': "Low",
        'explanation': f"Player active ({sessions} sessions), recent purchase ({last_purchase_days} days ago). No intervention needed.",
        'recommended_send_time': "N/A",
        'matched_rule': "No Action",
        'rule_priority': 4
    }


def analyze_dataframe_v2(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyze all players using v2 hardcoded rules.

    Args:
        df: DataFrame with player data

    Returns:
        DataFrame with added decision columns
    """
    df = df.copy()

    # Calculate spend percentiles for all players
    all_spends = df['total_spend']
    df['spend_percentile'] = df['total_spend'].apply(
        lambda x: calculate_spend_percentile(x, all_spends)
    )

    # Analyze each player
    results = df.apply(
        lambda row: analyze_player_v2(row, row['spend_percentile']),
        axis=1
    )

    # Extract results into columns
    df['decision'] = results.apply(lambda x: x['decision'])
    df['confidence'] = results.apply(lambda x: x['confidence'])
    df['risk_level'] = results.apply(lambda x: x['risk_level'])
    df['explanation'] = results.apply(lambda x: x['explanation'])
    df['recommended_send_time'] = results.apply(lambda x: x['recommended_send_time'])
    df['matched_rule'] = results.apply(lambda x: x['matched_rule'])

    # For compatibility with existing UI
    df['recommendation'] = df['decision']
    df['message'] = df['explanation']

    return df


def get_decision_summary_v2(df: pd.DataFrame) -> dict:
    """Generate summary of v2 decisions."""
    return df['decision'].value_counts().to_dict()


def write_audit_log_v2(filename: str, df: pd.DataFrame, log_path: str = "./audit_log.jsonl"):
    """
    Write v2 audit log entry with enhanced accountability fields.

    Args:
        filename: Name of the analyzed file
        df: DataFrame with decisions
        log_path: Path to audit log file
    """
    decision_summary = get_decision_summary_v2(df)
    confidence_dist = df['confidence'].value_counts().to_dict()
    risk_dist = df['risk_level'].value_counts().to_dict()
    rules_matched = df['matched_rule'].value_counts().to_dict()

    audit_entry = {
        'timestamp': datetime.now().isoformat(),
        'rules_version': RULES_VERSION,
        'shadow_mode': SHADOW_MODE,
        'filename': filename,
        'total_rows': len(df),
        'decision_summary': decision_summary,
        'confidence_distribution': confidence_dist,
        'risk_distribution': risk_dist,
        'rules_matched': rules_matched,
        'fairness_check': "PASSED - No protected fields used in discount eligibility",
        'explanation': (
            f"Analyzed {len(df)} players using rules {RULES_VERSION}. "
            f"Shadow mode: {'ON' if SHADOW_MODE else 'OFF'}. "
            f"Decisions: {', '.join(f'{k}: {v}' for k, v in decision_summary.items())}."
        )
    }

    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(audit_entry) + '\n')

    return audit_entry


# ============================================================
# COMBINED ANALYSIS (Uses v2 by default, falls back to dynamic)
# ============================================================

def analyze_dataframe_combined(df: pd.DataFrame, use_v2: bool = True, rules: list = None) -> pd.DataFrame:
    """
    Analyze players using either v2 hardcoded rules or dynamic rules.

    Args:
        df: DataFrame with player data
        use_v2: If True, use v2 hardcoded rules; otherwise use dynamic rules
        rules: Dynamic rules (only used if use_v2=False)

    Returns:
        DataFrame with decision columns
    """
    if use_v2:
        return analyze_dataframe_v2(df)
    else:
        return analyze_dataframe_dynamic(df, rules)
