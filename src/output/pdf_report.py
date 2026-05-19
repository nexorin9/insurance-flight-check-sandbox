"""PDF report generator for insurance flight check sandbox."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import List, Optional, Dict, Any
import os

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        PageBreak,
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


class RiskLevel(str, Enum):
    """Risk level enumeration."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @property
    def color(self) -> str:
        """Get CSS color for risk level."""
        colors_map = {
            RiskLevel.HIGH: "#DC2626",
            RiskLevel.MEDIUM: "#F59E0B",
            RiskLevel.LOW: "#16A34A",
        }
        return colors_map[self]

    @property
    def label(self) -> str:
        """Get Chinese label for risk level."""
        labels = {
            RiskLevel.HIGH: "高风险",
            RiskLevel.MEDIUM: "中风险",
            RiskLevel.LOW: "低风险",
        }
        return labels[self]


@dataclass
class ViolationRecord:
    """Violation record data structure."""
    patient_id: str
    rule_id: str
    rule_article: str
    risk_level: RiskLevel
    description: str
    suggestion: str = ""


@dataclass
class ReportMetadata:
    """Report metadata."""
    total_records: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    generated_at: datetime
    department: str = "医务科"


class PDFReportGenerator:
    """PDF report generator for insurance flight check results."""

    def __init__(self, output_path: str):
        """Initialize the PDF report generator.

        Args:
            output_path: Path to output PDF file.
        """
        self.output_path = output_path
        self.styles = getSampleStyleSheet() if REPORTLAB_AVAILABLE else None
        self._setup_styles()

    def _setup_styles(self):
        """Setup custom paragraph styles."""
        if not self.styles:
            return

        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            alignment=TA_CENTER,
            spaceAfter=20,
            textColor=colors.HexColor("#1E3A8A"),
        ))

        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=16,
            textColor=colors.HexColor("#374151"),
        ))

        # Normal text style
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
        ))

        # Risk badge style
        self.styles.add(ParagraphStyle(
            name='RiskHigh',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor("#DC2626"),
            fontName='Helvetica-Bold',
        ))
        self.styles.add(ParagraphStyle(
            name='RiskMedium',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor("#F59E0B"),
            fontName='Helvetica-Bold',
        ))
        self.styles.add(ParagraphStyle(
            name='RiskLow',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor("#16A34A"),
            fontName='Helvetica-Bold',
        ))

    def _create_table_style(self) -> TableStyle:
        """Create table style for violation table."""
        return TableStyle([
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),

            # Body
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),

            # Alignment
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])

    def _get_risk_style_name(self, risk_level: RiskLevel) -> str:
        """Get style name for risk level."""
        mapping = {
            RiskLevel.HIGH: 'RiskHigh',
            RiskLevel.MEDIUM: 'RiskMedium',
            RiskLevel.LOW: 'RiskLow',
        }
        return mapping.get(risk_level, 'CustomNormal')

    def generate(
        self,
        violations: List[ViolationRecord],
        metadata: ReportMetadata,
    ) -> bool:
        """Generate PDF report.

        Args:
            violations: List of violation records.
            metadata: Report metadata.

        Returns:
            True if generation succeeded, False otherwise.
        """
        if not REPORTLAB_AVAILABLE:
            raise RuntimeError("reportlab is not installed. Run: pip install reportlab")

        # Ensure output directory exists
        output_dir = os.path.dirname(self.output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        doc = SimpleDocTemplate(
            self.output_path,
            pagesize=A4,
            leftMargin=2*cm,
            rightMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm,
        )

        elements = []

        # Title
        elements.append(Paragraph(
            "医保飞行检查自检报告",
            self.styles['CustomTitle']
        ))
        elements.append(Spacer(1, 0.5*cm))

        # Metadata section
        meta_data = [
            ["科室:", metadata.department],
            ["生成时间:", metadata.generated_at.strftime("%Y-%m-%d %H:%M:%S")],
            ["收费记录总数:", str(metadata.total_records)],
            ["高风险条数:", str(metadata.high_risk_count)],
            ["中风险条数:", str(metadata.medium_risk_count)],
            ["低风险条数:", str(metadata.low_risk_count)],
        ]
        meta_table = Table(meta_data, colWidths=[4*cm, 6*cm])
        meta_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor("#374151")),
        ]))
        elements.append(meta_table)
        elements.append(Spacer(1, 0.5*cm))

        # Summary section
        elements.append(Paragraph("风险统计", self.styles['SectionHeader']))
        summary_data = [
            ["风险等级", "数量", "说明"],
            ["高风险", str(metadata.high_risk_count), "需立即整改"],
            ["中风险", str(metadata.medium_risk_count), "需关注并整改"],
            ["低风险", str(metadata.low_risk_count), "建议优化"],
        ]
        summary_table = Table(summary_data, colWidths=[3*cm, 2*cm, 6*cm])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#6B7280")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.5*cm))

        # Violations section
        if violations:
            elements.append(Paragraph("违规详情", self.styles['SectionHeader']))

            # Table header
            table_data = [
                ["患者ID", "条款", "风险等级", "违规描述", "整改建议"]
            ]

            # Table body
            for v in violations:
                risk_label = f"[{v.risk_level.label}]"
                table_data.append([
                    v.patient_id,
                    v.rule_article,
                    risk_label,
                    v.description[:50] + ("..." if len(v.description) > 50 else ""),
                    v.suggestion[:50] + ("..." if len(v.suggestion) > 50 else "") if v.suggestion else "-",
                ])

            col_widths = [2.5*cm, 2.5*cm, 2*cm, 4*cm, 4*cm]
            violations_table = Table(table_data, colWidths=col_widths, repeatRows=1)
            violations_table.setStyle(self._create_table_style())
            elements.append(violations_table)
        else:
            elements.append(Paragraph(
                "未发现违规记录。",
                self.styles['CustomNormal']
            ))

        elements.append(Spacer(1, 0.5*cm))

        # Rules index section
        elements.append(Paragraph("条款索引", self.styles['SectionHeader']))
        if violations:
            rules = sorted(set(v.rule_article for v in violations))
            rules_text = "、".join(rules)
            elements.append(Paragraph(
                f"本报告涉及条款：{rules_text}",
                self.styles['CustomNormal']
            ))
        else:
            elements.append(Paragraph(
                "无",
                self.styles['CustomNormal']
            ))

        # Build PDF
        doc.build(elements)
        return True

    def generate_from_dict(
        self,
        violations_data: List[Dict[str, Any]],
        metadata_dict: Dict[str, Any],
    ) -> bool:
        """Generate PDF report from dictionary data.

        Args:
            violations_data: List of violation dictionaries.
            metadata_dict: Metadata dictionary.

        Returns:
            True if generation succeeded.
        """
        # Parse violations
        violations = []
        for v in violations_data:
            risk_str = v.get("risk_level", "low").lower()
            try:
                risk_level = RiskLevel(risk_str)
            except ValueError:
                risk_level = RiskLevel.LOW

            violation = ViolationRecord(
                patient_id=v.get("patient_id", "P_UNKNOWN"),
                rule_id=v.get("rule_id", "UNKNOWN"),
                rule_article=v.get("rule_article", "N/A"),
                risk_level=risk_level,
                description=v.get("description", ""),
                suggestion=v.get("suggestion", ""),
            )
            violations.append(violation)

        # Parse metadata
        metadata = ReportMetadata(
            total_records=metadata_dict.get("total_records", 0),
            high_risk_count=metadata_dict.get("high_risk_count", 0),
            medium_risk_count=metadata_dict.get("medium_risk_count", 0),
            low_risk_count=metadata_dict.get("low_risk_count", 0),
            generated_at=metadata_dict.get("generated_at", datetime.now()),
            department=metadata_dict.get("department", "医务科"),
        )

        return self.generate(violations, metadata)


def generate_report(
    output_path: str,
    violations: List[ViolationRecord],
    metadata: ReportMetadata,
) -> bool:
    """Generate a PDF report.

    Args:
        output_path: Path to output PDF file.
        violations: List of violation records.
        metadata: Report metadata.

    Returns:
        True if generation succeeded.
    """
    generator = PDFReportGenerator(output_path)
    return generator.generate(violations, metadata)