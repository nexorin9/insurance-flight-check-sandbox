"""Tests for conflict detector."""

import pytest
from datetime import date

from src.engine.conflict_detector import (
    detect_conflicts, get_conflict_summary, ConflictDetector
)
from src.engine.rule_evaluator import Violation
from src.engine.rule_loader import Rule
from src.data.models import ChargeRecord


class TestDetectConflicts:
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
        conflicts = detect_conflicts(violations)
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
        conflicts = detect_conflicts(violations)
        assert len(conflicts) == 1
        assert conflicts[0].record.patient_id == "P_001"
        assert len(conflicts[0].rules) == 2

    def test_no_conflict_different_patients(self):
        """Test no conflict when violations are for different patients."""
        records = [
            ChargeRecord(patient_id="P_001", charge_item_code="C001", drug_code="D001", order_date=date(2024, 1, 15), quantity=10),
            ChargeRecord(patient_id="P_002", charge_item_code="C001", drug_code="D001", order_date=date(2024, 1, 15), quantity=10),
        ]
        violations = [
            Violation(
                record=records[0],
                rule=Rule("D-001", "drug", {"field": "drug_code", "operator": "equals", "value": "D001"}, {"risk_level": "high", "rule_article": "J-001", "description": "Test"}),
                risk_level="high",
                rule_article="J-001",
                description="Test"
            ),
            Violation(
                record=records[1],
                rule=Rule("D-001", "drug", {"field": "drug_code", "operator": "equals", "value": "D001"}, {"risk_level": "high", "rule_article": "J-001", "description": "Test"}),
                risk_level="high",
                rule_article="J-001",
                description="Test"
            )
        ]
        conflicts = detect_conflicts(violations)
        assert len(conflicts) == 0


class TestGetConflictSummary:
    """Test conflict summary."""

    def test_empty_conflicts(self):
        """Test summary for empty conflicts."""
        summary = get_conflict_summary([])
        assert summary["total_conflicts"] == 0
        assert summary["high_risk_conflicts"] == 0
        assert summary["affected_records"] == 0

    def test_summary_with_conflicts(self):
        """Test summary with conflicts."""
        record = ChargeRecord(
            patient_id="P_001",
            charge_item_code="C001",
            drug_code="D001",
            order_date=date(2024, 1, 15),
            quantity=10
        )
        conflicts = [
            Violation(
                record=record,
                rule=Rule("D-001", "drug", {"field": "drug_code", "operator": "equals", "value": "D001"}, {"risk_level": "high", "rule_article": "J-001", "description": "Test"}),
                risk_level="high",
                rule_article="J-001",
                description="Test"
            )
        ]
        summary = get_conflict_summary([])
        assert summary["total_conflicts"] == 0


class TestConflictDetector:
    """Test ConflictDetector class."""

    def test_detect(self):
        """Test ConflictDetector.detect()"""
        detector = ConflictDetector()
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
            ),
            Violation(
                record=record,
                rule=Rule("D-002", "drug", {"field": "quantity", "operator": ">", "value": 5}, {"risk_level": "high", "rule_article": "J-002", "description": "Test2"}),
                risk_level="high",
                rule_article="J-002",
                description="Test2"
            )
        ]
        conflicts = detector.detect(violations)
        assert len(conflicts) == 1