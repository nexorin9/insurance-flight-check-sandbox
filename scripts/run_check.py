"""CLI for running insurance flight check."""

import argparse
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.engine import create_engine, RuleEvaluator
from src.engine.conflict_detector import detect_conflicts
from src.data.csv_parser import parse_csv, write_errors_csv
from src.llm.suggestion import LLMSuggestionGenerator
from src.output.pdf_report import (
    PDFReportGenerator,
    ViolationRecord,
    ReportMetadata,
    RiskLevel
)


def print_violations(violations, verbose=False):
    """Print violation summary."""
    if not violations:
        print("未发现违规记录。")
        return

    # Group by risk level
    high = [v for v in violations if v.risk_level == "high"]
    medium = [v for v in violations if v.risk_level == "medium"]
    low = [v for v in violations if v.risk_level == "low"]

    print(f"\n{'='*60}")
    print(f"违规检测结果：共发现 {len(violations)} 条违规记录")
    print(f"{'='*60}")
    print(f"  高风险：{len(high)} 条")
    print(f"  中风险：{len(medium)} 条")
    print(f"  低风险：{len(low)} 条")

    if verbose:
        print(f"\n{'='*60}")
        print("违规详情：")
        print(f"{'='*60}")

        for i, v in enumerate(violations, 1):
            print(f"\n[{i}] {v.record.patient_id}")
            print(f"    规则ID: {v.rule.rule_id}")
            print(f"    风险等级: {v.risk_level.upper()}")
            print(f"    条款: {v.rule_article}")
            print(f"    说明: {v.description}")
            if hasattr(v.record, 'charge_item_code'):
                print(f"    收费项目: {v.record.charge_item_code}")
            if hasattr(v.record, 'drug_code') and v.record.drug_code:
                print(f"    药品编码: {v.record.drug_code}")


def run_check(input_file, rules_dir="rules", output_file=None, demo=False, verbose=False, pdf_output=None):
    """
    Run insurance flight check on input CSV file.

    Args:
        input_file: Path to input CSV file
        rules_dir: Path to rules directory
        output_file: Optional output file for results
        demo: Use demo mode with sample data
        verbose: Print detailed violation info
        pdf_output: Optional output path for PDF report
    """
    print(f"\n{'='*60}")
    print("保险飞行检查 - 规则检测工具")
    print(f"{'='*60}\n")

    # Load rules
    print("正在加载规则...")
    engine = RuleEvaluator(rules_dir=rules_dir)
    engine.load_rules()
    rule_count = len(engine.rules)
    print(f"已加载 {rule_count} 条规则")

    # Parse CSV
    print(f"\n正在解析输入文件: {input_file}")
    records, errors = parse_csv(input_file)

    if errors:
        print(f"解析时发现 {len(errors)} 条错误记录")
        error_csv = str(input_file).replace(".csv", "_errors.csv")
        write_errors_csv(errors, error_csv)
        print(f"错误详情已写入: {error_csv}")

    print(f"成功解析 {len(records)} 条收费记录")

    if not records:
        print("没有可检查的记录，退出。")
        return

    # Evaluate rules
    print("\n正在进行规则检测...")
    violations = engine.evaluate(records)
    print(f"检测完成，发现 {len(violations)} 条违规记录")

    # Check for conflicts
    conflicts = detect_conflicts(violations)
    if conflicts:
        print(f"\n警告：发现 {len(conflicts)} 条疑似冲突规则，需要人工复核")

    # Print results
    print_violations(violations, verbose=verbose)

    # Generate PDF report if requested
    if pdf_output:
        print(f"\n正在生成 PDF 报告: {pdf_output}")
        try:
            # Generate LLM suggestions (with degradation)
            llm_gen = LLMSuggestionGenerator()
            suggestion_results = {}
            for v in violations:
                result = llm_gen.generate_single(v)
                suggestion_results[v.violation_id] = result.suggestion if result.success else ""

            # Convert violations to PDF format
            pdf_violations = []
            for v in violations:
                risk_level = RiskLevel(v.risk_level)
                suggestion = suggestion_results.get(v.violation_id, "")
                pdf_violations.append(ViolationRecord(
                    patient_id=v.record.patient_id,
                    rule_id=v.rule.rule_id,
                    rule_article=v.rule_article,
                    risk_level=risk_level,
                    description=v.description,
                    suggestion=suggestion
                ))

            # Create metadata
            metadata = ReportMetadata(
                total_records=len(records),
                high_risk_count=len([v for v in violations if v.risk_level == "high"]),
                medium_risk_count=len([v for v in violations if v.risk_level == "medium"]),
                low_risk_count=len([v for v in violations if v.risk_level == "low"]),
                generated_at=datetime.now(),
                department="医务科"
            )

            # Generate PDF
            pdf_gen = PDFReportGenerator(pdf_output)
            pdf_gen.generate(pdf_violations, metadata)
            print(f"PDF 报告已生成: {pdf_output}")
        except Exception as e:
            print(f"生成 PDF 报告时出错: {e}")
            import traceback
            traceback.print_exc()

    # Save results if output specified
    if output_file:
        import json
        results = {
            "total_records": len(records),
            "total_violations": len(violations),
            "high_risk": len([v for v in violations if v.risk_level == "high"]),
            "medium_risk": len([v for v in violations if v.risk_level == "medium"]),
            "low_risk": len([v for v in violations if v.risk_level == "low"]),
            "conflicts": len(conflicts),
            "violations": [
                {
                    "patient_id": v.record.patient_id,
                    "rule_id": v.rule.rule_id,
                    "risk_level": v.risk_level,
                    "rule_article": v.rule_article,
                    "description": v.description
                }
                for v in violations
            ]
        }
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n结果已保存至: {output_file}")

    return violations


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="保险飞行检查 - 规则检测工具",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "--input", "-i",
        help="输入CSV文件路径"
    )
    parser.add_argument(
        "--rules", "-r",
        default="rules",
        help="规则目录路径 (默认: rules)"
    )
    parser.add_argument(
        "--output", "-o",
        help="输出JSON文件路径 (可选)"
    )
    parser.add_argument(
        "--demo", "-d",
        action="store_true",
        help="使用样例数据进行演示"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="打印详细的违规信息"
    )
    parser.add_argument(
        "--pdf",
        help="输出 PDF 报告路径"
    )

    args = parser.parse_args()

    if args.demo:
        input_file = "data/sample_charges.csv"
        if not Path(input_file).exists():
            print(f"错误：样例数据文件不存在: {input_file}")
            print("请确保在项目根目录运行此命令。")
            sys.exit(1)
    elif args.input:
        input_file = args.input
        if not Path(input_file).exists():
            print(f"错误：输入文件不存在: {input_file}")
            sys.exit(1)
    else:
        parser.print_help()
        print("\n请指定 --input <文件> 或 --demo")
        sys.exit(1)

    try:
        run_check(
            input_file=input_file,
            rules_dir=args.rules,
            output_file=args.output,
            demo=args.demo,
            verbose=args.verbose,
            pdf_output=args.pdf
        )
    except Exception as e:
        print(f"\n错误：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()