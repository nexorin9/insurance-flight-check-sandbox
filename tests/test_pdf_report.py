"""Tests for PDF report generator."""

import os
import tempfile
from datetime import datetime
from src.output.pdf_report import (
    PDFReportGenerator,
    RiskLevel,
    ViolationRecord,
    ReportMetadata,
)


def test_pdf_report_generator_init():
    """Test PDFReportGenerator initialization."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        temp_path = f.name

    try:
        generator = PDFReportGenerator(temp_path)
        assert generator.output_path == temp_path
        assert generator.styles is not None
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def test_risk_level_properties():
    """Test RiskLevel enum properties."""
    assert RiskLevel.HIGH.color == "#DC2626"
    assert RiskLevel.HIGH.label == "高风险"

    assert RiskLevel.MEDIUM.color == "#F59E0B"
    assert RiskLevel.MEDIUM.label == "中风险"

    assert RiskLevel.LOW.color == "#16A34A"
    assert RiskLevel.LOW.label == "低风险"


def test_violation_record():
    """Test ViolationRecord dataclass."""
    record = ViolationRecord(
        patient_id="P_123456",
        rule_id="D_001",
        rule_article="J-2023-003",
        risk_level=RiskLevel.HIGH,
        description="中药注射剂超适应证使用",
        suggestion="停止使用并更换药品",
    )
    assert record.patient_id == "P_123456"
    assert record.risk_level == RiskLevel.HIGH


def test_report_metadata():
    """Test ReportMetadata dataclass."""
    metadata = ReportMetadata(
        total_records=50,
        high_risk_count=2,
        medium_risk_count=3,
        low_risk_count=5,
        generated_at=datetime.now(),
        department="测试科室",
    )
    assert metadata.total_records == 50
    assert metadata.high_risk_count == 2
    assert metadata.department == "测试科室"


def test_pdf_generation():
    """Test PDF generation with sample data."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        temp_path = f.name

    try:
        violations = [
            ViolationRecord(
                patient_id="P_123456",
                rule_id="D_001",
                rule_article="J-2023-003",
                risk_level=RiskLevel.HIGH,
                description="中药注射剂超适应证使用",
                suggestion="停止使用并更换药品",
            ),
            ViolationRecord(
                patient_id="P_234567",
                rule_id="C_002",
                rule_article="M-2024-015",
                risk_level=RiskLevel.MEDIUM,
                description="手术耗材计费项目对应错误",
                suggestion="核对耗材编码",
            ),
        ]

        metadata = ReportMetadata(
            total_records=50,
            high_risk_count=1,
            medium_risk_count=1,
            low_risk_count=0,
            generated_at=datetime.now(),
            department="医务科",
        )

        generator = PDFReportGenerator(temp_path)
        result = generator.generate(violations, metadata)

        assert result is True
        assert os.path.exists(temp_path)
        assert os.path.getsize(temp_path) > 0

    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def test_pdf_generation_empty_violations():
    """Test PDF generation with no violations."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        temp_path = f.name

    try:
        metadata = ReportMetadata(
            total_records=50,
            high_risk_count=0,
            medium_risk_count=0,
            low_risk_count=0,
            generated_at=datetime.now(),
        )

        generator = PDFReportGenerator(temp_path)
        result = generator.generate([], metadata)

        assert result is True
        assert os.path.exists(temp_path)

    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def test_generate_from_dict():
    """Test generation from dictionary data."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        temp_path = f.name

    try:
        violations_data = [
            {
                "patient_id": "P_123456",
                "rule_id": "D_001",
                "rule_article": "J-2023-003",
                "risk_level": "high",
                "description": "测试描述",
                "suggestion": "测试建议",
            }
        ]

        metadata_dict = {
            "total_records": 50,
            "high_risk_count": 1,
            "medium_risk_count": 0,
            "low_risk_count": 0,
            "generated_at": datetime.now(),
            "department": "测试科室",
        }

        generator = PDFReportGenerator(temp_path)
        result = generator.generate_from_dict(violations_data, metadata_dict)

        assert result is True
        assert os.path.exists(temp_path)

    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)