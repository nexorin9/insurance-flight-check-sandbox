"""Tests for CSV parser."""

import pytest
from pathlib import Path
import csv
import tempfile
import os

from src.data.csv_parser import parse_csv, write_errors_csv
from src.data.models import ChargeRecord


class TestCsvParser:
    """Test CSV parser functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.sample_csv = os.path.join(self.temp_dir, "sample.csv")

    def teardown_method(self):
        """Clean up temp files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_csv(self, content: str):
        """Helper to create CSV file with given content."""
        with open(self.sample_csv, "w", encoding="utf-8", newline="") as f:
            f.write(content)

    def test_parse_valid_csv(self):
        """Test parsing a valid CSV file."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
P_123456,C001,D001,2024-01-15,10
P_234567,C002,D002,2024-01-16,5"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 2
        assert len(errors) == 0
        assert records[0].patient_id == "P_123456"
        assert records[0].charge_item_code == "C001"
        assert records[1].patient_id == "P_234567"

    def test_parse_csv_with_missing_optional_field(self):
        """Test parsing CSV where drug_code is optional."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
P_123456,C001,,2024-01-15,10"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 1
        assert len(errors) == 0
        assert records[0].drug_code is None

    def test_parse_csv_with_empty_rows(self):
        """Test skipping empty rows."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
P_123456,C001,D001,2024-01-15,10

P_234567,C002,D002,2024-01-16,5

"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 2
        assert len(errors) == 0

    def test_parse_csv_with_invalid_record(self):
        """Test parsing CSV with one invalid record."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
P_123456,C001,D001,2024-01-15,10
INVALID_RECORD,C002,D002,2024-01-16,5
P_345678,C003,D003,2024-01-17,3"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 2  # Only valid records
        assert len(errors) == 1   # One error
        assert errors[0]["row"] == 3  # Row number (1-indexed header = 1, data starts at 2)

    def test_parse_csv_missing_required_field(self):
        """Test parsing CSV with missing required field."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
,C001,D001,2024-01-15,10"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 0
        assert len(errors) == 1
        assert "patient_id" in str(errors[0]["field"]) or "patient_id" in errors[0]["message"]

    def test_parse_csv_invalid_date_format(self):
        """Test parsing CSV with invalid date format."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
P_123456,C001,D001,2024/01/15,10"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 0
        assert len(errors) == 1

    def test_parse_csv_negative_quantity(self):
        """Test parsing CSV with negative quantity."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
P_123456,C001,D001,2024-01-15,-5"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 0
        assert len(errors) == 1

    def test_write_errors_csv(self):
        """Test writing errors to CSV."""
        errors = [
            {"row": 2, "field": "patient_id", "message": "Invalid format"},
            {"row": 5, "field": "quantity", "message": "Must be positive"}
        ]
        output_path = os.path.join(self.temp_dir, "errors.csv")

        write_errors_csv(errors, output_path)

        assert Path(output_path).exists()
        with open(output_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["row"] == "2"
        assert rows[1]["row"] == "5"

    def test_parse_nonexistent_file(self):
        """Test parsing a non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            parse_csv("/nonexistent/path/to/file.csv")

    def test_parse_csv_empty_file(self):
        """Test parsing an empty CSV file."""
        content = """patient_id,charge_item_code,drug_code,order_date,quantity
"""
        self._create_csv(content)

        records, errors = parse_csv(self.sample_csv)

        assert len(records) == 0
        assert len(errors) == 0