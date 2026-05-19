"""Tests for data models."""

import pytest
from datetime import date
from src.data.models import ChargeRecord


class TestChargeRecord:
    """Test ChargeRecord model validation"""

    def test_valid_charge_record(self):
        """Test creating a valid charge record"""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="A001",
            drug_code="D_001",
            order_date="2024-01-15",
            quantity=10.0,
        )
        assert record.patient_id == "P_123456"
        assert record.charge_item_code == "A001"
        assert record.drug_code == "D_001"
        assert record.order_date == date(2024, 1, 15)
        assert record.quantity == 10.0

    def test_patient_id_format(self):
        """Test patient_id format validation (P_XXXXXX)"""
        # Valid
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="A001",
            order_date="2024-01-15",
            quantity=1.0,
        )
        assert record.patient_id == "P_123456"

    def test_patient_id_invalid_no_prefix(self):
        """Test patient_id must start with P_"""
        with pytest.raises(ValueError, match="must start with 'P_'"):
            ChargeRecord(
                patient_id="123456",
                charge_item_code="A001",
                order_date="2024-01-15",
                quantity=1.0,
            )

    def test_charge_item_code_non_empty(self):
        """Test charge_item_code cannot be empty"""
        with pytest.raises(ValueError, match="cannot be empty"):
            ChargeRecord(
                patient_id="P_123456",
                charge_item_code="",
                order_date="2024-01-15",
                quantity=1.0,
            )

    def test_drug_code_optional(self):
        """Test drug_code is optional"""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="A001",
            order_date="2024-01-15",
            quantity=1.0,
        )
        assert record.drug_code is None

    def test_drug_code_format(self):
        """Test drug_code format validation when provided"""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="A001",
            drug_code="D_002",
            order_date="2024-01-15",
            quantity=1.0,
        )
        assert record.drug_code == "D_002"

    def test_order_date_format(self):
        """Test order_date format validation (YYYY-MM-DD)"""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="A001",
            order_date="2024-06-20",
            quantity=1.0,
        )
        assert record.order_date == date(2024, 6, 20)

    def test_order_date_invalid_format(self):
        """Test order_date invalid format raises error"""
        with pytest.raises(Exception):
            ChargeRecord(
                patient_id="P_123456",
                charge_item_code="A001",
                order_date="2024/06/20",
                quantity=1.0,
            )

    def test_quantity_positive(self):
        """Test quantity must be positive"""
        record = ChargeRecord(
            patient_id="P_123456",
            charge_item_code="A001",
            order_date="2024-01-15",
            quantity=0.5,
        )
        assert record.quantity == 0.5

    def test_quantity_zero_invalid(self):
        """Test quantity zero is invalid"""
        with pytest.raises(ValueError, match="must be positive"):
            ChargeRecord(
                patient_id="P_123456",
                charge_item_code="A001",
                order_date="2024-01-15",
                quantity=0,
            )

    def test_quantity_negative_invalid(self):
        """Test negative quantity is invalid"""
        with pytest.raises(ValueError, match="must be positive"):
            ChargeRecord(
                patient_id="P_123456",
                charge_item_code="A001",
                order_date="2024-01-15",
                quantity=-1.0,
            )