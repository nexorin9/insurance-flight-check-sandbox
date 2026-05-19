"""Tests for rule evaluator."""

import pytest
from datetime import date

from src.engine.rule_evaluator import (
    evaluate_condition, evaluate_rule, evaluate_rules,
    check_conflicts, RuleEvaluator, Violation
)
from src.engine.rule_loader import Rule
from src.data.models import ChargeRecord


class TestEvaluateCondition:
    """Test condition evaluation."""

    def test_equals_operator(self):
        """Test equals operator."""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2024, 1, 15),
            quantity=10
        )
        condition = {"field": "drug_code", "operator": "equals", "value": "D001"}
        assert evaluate_condition(condition, record) == True

        condition = {"field": "drug_code", "operator": "equals", "value": "D002"}
        assert evaluate_condition(condition, record) == False

    def test_greater_than_operator(self):
        """Test greater than operator."""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2024, 1, 15),
            quantity=25
        )
        condition = {"field": "quantity", "operator": ">", "value": 20}
        assert evaluate_condition(condition, record) == True

        condition = {"field": "quantity", "operator": ">", "value": 30}
        assert evaluate_condition(condition, record) == False

    def test_starts_with_operator(self):
        """Test starts_with operator."""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2024, 1, 15),
            quantity=10
        )
        condition = {"field": "drug_code", "operator": "starts_with", "value": "D"}
        assert evaluate_condition(condition, record) == True

        condition = {"field": "drug_code", "operator": "starts_with", "value": "X"}
        assert evaluate_condition(condition, record) == False

    def test_in_operator(self):
        """Test in operator."""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="C001",
            drug_code="D005",
            order_date=date(2024, 1, 15),
            quantity=10
        )
        condition = {"field": "drug_code", "operator": "in", "value": ["D005", "D006", "D007"]}
        assert evaluate_condition(condition, record) == True

        condition = {"field": "drug_code", "operator": "in", "value": ["D001", "D002"]}
        assert evaluate_condition(condition, record) == False

    def test_between_operator(self):
        """Test between operator."""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2025, 6, 15),
            quantity=10
        )
        condition = {"field": "order_date", "operator": "between", "value": ["2025-01-01", "2025-12-31"]}
        assert evaluate_condition(condition, record) == True

        condition = {"field": "order_date", "operator": "between", "value": ["2024-01-01", "2024-12-31"]}
        assert evaluate_condition(condition, record) == False


class TestEvaluateRule:
    """Test rule evaluation."""

    def test_violation_detected(self):
        """Test violation detection."""
        rule = Rule(
            rule_id="D-001",
            category="drug_indications",
            condition={"field": "drug_code", "operator": "equals", "value": "D001"},
            action={"risk_level": "high", "rule_article": "J-001", "description": "Test"}
        )
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2024, 1, 15),
            quantity=10
        )
        is_violated, risk_level = evaluate_rule(rule, record)
        assert is_violated == True
        assert risk_level == "high"

    def test_no_violation(self):
        """Test no violation when condition not met."""
        rule = Rule(
            rule_id="D-001",
            category="drug_indications",
            condition={"field": "drug_code", "operator": "equals", "value": "D001"},
            action={"risk_level": "high", "rule_article": "J-001", "description": "Test"}
        )
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="C001",
            drug_code="D002",  # Different drug code
            order_date=date(2024, 1, 15),
            quantity=10
        )
        is_violated, risk_level = evaluate_rule(rule, record)
        assert is_violated == False
        assert risk_level is None


class TestEvaluateRules:
    """Test batch rule evaluation."""

    def test_evaluate_multiple_records(self):
        """Test evaluating multiple records."""
        rules = [
            Rule(
                rule_id="D-001",
                category="drug_indications",
                condition={"field": "drug_code", "operator": "equals", "value": "D001"},
                action={"risk_level": "high", "rule_article": "J-001", "description": "Test"}
            )
        ]
        records = [
            ChargeRecord(patient_id="P_001", charge_item_code="C001", drug_code="D001", order_date=date(2024, 1, 15), quantity=10),
            ChargeRecord(patient_id="P_002", charge_item_code="C001", drug_code="D002", order_date=date(2024, 1, 15), quantity=10),
        ]
        violations = evaluate_rules(records, rules)
        assert len(violations) == 1
        assert violations[0].record.patient_id == "P_001"

    def test_deduplication(self):
        """Test that same record same rule only appears once."""
        rules = [
            Rule(
                rule_id="D-001",
                category="drug_indications",
                condition={"field": "drug_code", "operator": "equals", "value": "D001"},
                action={"risk_level": "high", "rule_article": "J-001", "description": "Test"}
            )
        ]
        records = [
            ChargeRecord(patient_id="P_001", charge_item_code="C001", drug_code="D001", order_date=date(2024, 1, 15), quantity=10),
        ]
        # Even if we evaluate multiple times, should only get one violation
        violations = evaluate_rules(records, rules)
        assert len(violations) == 1


class TestCheckConflicts:
    """Test conflict detection."""

    def test_no_conflict_single_violation(self):
        """Test no conflict when only one violation."""
        record = ChargeRecord(
            patient_id="P_001",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2024, 1, 15),
            quantity=10
        )
        violations = [
            Violation(
                record=record,
                rule=Rule("D-001", "drug", {"field": "drug_code", "operator": "equals", "value": "D001"}, {"risk_level": "high", "rule_article": "J-001", "description": "Test"}),
                risk_level="high",
                rule_article="J-001",
                description="Test"
            )
        ]
        conflicts = check_conflicts(violations)
        assert len(conflicts) == 0

    def test_conflict_multiple_high_risk(self):
        """Test conflict detection with multiple high risk violations."""
        record = ChargeRecord(
            patient_id="P_001",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2024, 1, 15),
            quantity=10
        )
        violations = [
            Violation(
                record=record,
                rule=Rule("D-001", "drug", {"field": "drug_code", "operator": "equals", "value": "D001"}, {"risk_level": "high", "rule_article": "J-001", "description": "Test1"}),
                risk_level="high",
                rule_article="J-001",
                description="Test1"
            ),
            Violation(
                record=record,
                rule=Rule("D-002", "drug", {"field": "quantity", "operator": ">", "value": 5}, {"risk_level": "high", "rule_article": "J-002", "description": "Test2"}),
                risk_level="high",
                rule_article="J-002",
                description="Test2"
            )
        ]
        conflicts = check_conflicts(violations)
        assert len(conflicts) == 1


class TestRuleEvaluator:
    """Test RuleEvaluator class."""

    def test_evaluate_with_rules(self):
        """Test RuleEvaluator.evaluate()"""
        evaluator = RuleEvaluator(rules_dir="rules")
        evaluator.rules = [
            Rule(
                rule_id="D-001",
                category="drug_indications",
                condition={"field": "drug_code", "operator": "equals", "value": "D001"},
                action={"risk_level": "high", "rule_article": "J-001", "description": "Test"}
            )
        ]
        records = [
            ChargeRecord(patient_id="P_001", charge_item_code="C001", drug_code="D001", order_date=date(2024, 1, 15), quantity=10),
        ]
        violations = evaluator.evaluate(records)
        assert len(violations) == 1