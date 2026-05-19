"""Engine module for insurance flight check sandbox.

This module provides the core rule engine functionality including:
- Rule loading from JSON files
- Rule evaluation against charge records
- Conflict detection for multiple violations
"""

from src.engine.rule_loader import RuleLoader, Rule, load_rules_from_directory
from src.engine.rule_evaluator import (
    RuleEvaluator,
    evaluate_condition,
    evaluate_rule,
    evaluate_rules,
    check_records,
    check_conflicts,
    Violation,
    ConflictRule
)
from src.engine.conflict_detector import ConflictDetector, detect_conflicts, get_conflict_summary

__all__ = [
    # Rule loader
    "RuleLoader",
    "Rule",
    "load_rules_from_directory",
    # Rule evaluator
    "RuleEvaluator",
    "evaluate_condition",
    "evaluate_rule",
    "evaluate_rules",
    "check_records",
    "Violation",
    "ConflictRule",
    # Conflict detector
    "ConflictDetector",
    "detect_conflicts",
    "get_conflict_summary",
]


def create_engine(rules_dir: str = "rules") -> RuleEvaluator:
    """Create and configure a rule engine with default settings."""
    engine = RuleEvaluator(rules_dir=rules_dir)
    engine.load_rules()
    return engine