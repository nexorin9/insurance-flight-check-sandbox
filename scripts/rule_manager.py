"""Rule manager CLI for insurance flight check sandbox.

Provides commands for managing the rule knowledge base:
- list: List all rules with versions
- add: Add new rules to the rule base
- export: Export rules as Markdown for printing/review
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Any

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.engine.rule_loader import load_rules_from_directory


def list_rules(rules_dir: str = "rules") -> None:
    """List all rules with their versions."""
    rules = load_rules_from_directory(rules_dir)

    if not rules:
        print("未找到规则。")
        return

    # Group by category
    categories: Dict[str, List[Any]] = {}
    for rule in rules:
        cat = rule.category
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(rule)

    print(f"\n{'='*70}")
    print(f"规则知识库 - 共 {len(rules)} 条规则")
    print(f"{'='*70}")

    for category, category_rules in sorted(categories.items()):
        print(f"\n【{category}】- {len(category_rules)} 条")
        print("-" * 70)

        for rule in category_rules:
            print(f"  [{rule.rule_id}]")
            action = rule.action if hasattr(rule, 'action') else {}
            print(f"    条款: {action.get('rule_article', 'N/A')}")
            print(f"    风险等级: {action.get('risk_level', 'unknown')}")
            print(f"    版本: {rule.version}")
            print(f"    生效日期: {rule.effective_date or 'N/A'}")
            print()


def add_rule(rule_file: str, new_rule: Dict[str, Any], rules_dir: str = "rules") -> None:
    """Add a new rule to the rule base."""
    rule_path = Path(rules_dir) / rule_file

    # Load existing rules
    if rule_path.exists():
        with open(rule_path, "r", encoding="utf-8") as f:
            existing_rules = json.load(f)
    else:
        existing_rules = []

    # Validate new rule has required fields
    required_fields = ["rule_id", "category", "condition", "action"]
    for field in required_fields:
        if field not in new_rule:
            print(f"错误：规则缺少必需字段 '{field}'")
            sys.exit(1)

    # Check for duplicate rule_id
    for rule in existing_rules:
        if rule.get("rule_id") == new_rule.get("rule_id"):
            print(f"错误：规则 ID '{new_rule['rule_id']}' 已存在")
            sys.exit(1)

    # Add new rule
    existing_rules.append(new_rule)

    # Save
    with open(rule_path, "w", encoding="utf-8") as f:
        json.dump(existing_rules, f, ensure_ascii=False, indent=2)

    print(f"规则 '{new_rule['rule_id']}' 已添加到 {rule_file}")


def export_rules(rules_dir: str = "rules", output_file: str = None) -> None:
    """Export rules as Markdown for printing/review."""
    rules = load_rules_from_directory(rules_dir)

    if not rules:
        print("未找到规则。")
        return

    md_lines = ["# 医保规则知识库\n"]

    # Group by category
    categories: Dict[str, List[Any]] = {}
    for rule in rules:
        cat = rule.category
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(rule)

    for category, category_rules in sorted(categories.items()):
        md_lines.append(f"\n## {category}\n")
        md_lines.append(f"共 {len(category_rules)} 条规则\n")

        for rule in category_rules:
            md_lines.append(f"\n### {rule.rule_id}\n")
            action = rule.action if hasattr(rule, 'action') else {}
            md_lines.append(f"- **条款**: {action.get('rule_article', 'N/A')}")
            md_lines.append(f"- **风险等级**: {action.get('risk_level', 'unknown')}")
            md_lines.append(f"- **版本**: {rule.version}")
            md_lines.append(f"- **生效日期**: {rule.effective_date or 'N/A'}")

            # Add condition description
            condition = rule.condition if hasattr(rule, 'condition') else {}
            if condition:
                md_lines.append(f"- **条件**: {json.dumps(condition, ensure_ascii=False)}")

            md_lines.append(f"- **描述**: {action.get('description', 'N/A')}")

    md_content = "\n".join(md_lines)

    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(md_content)
        print(f"规则已导出至: {output_file}")
    else:
        print(md_content)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="医保规则知识库管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "command",
        choices=["list", "add", "export"],
        help="命令: list(列出规则), add(添加规则), export(导出规则)"
    )
    parser.add_argument(
        "--rules", "-r",
        default="rules",
        help="规则目录路径 (默认: rules)"
    )
    parser.add_argument(
        "--output", "-o",
        help="输出文件路径 (用于 export 命令)"
    )
    parser.add_argument(
        "--rule-file", "-f",
        help="规则文件 (用于 add 命令, 如 drug_indications.json)"
    )
    parser.add_argument(
        "--rule-id",
        help="规则ID (用于 add 命令)"
    )
    parser.add_argument(
        "--category",
        help="规则类别 (用于 add 命令)"
    )
    parser.add_argument(
        "--article",
        help="条款索引 (用于 add 命令)"
    )
    parser.add_argument(
        "--risk-level",
        choices=["high", "medium", "low"],
        help="风险等级 (用于 add 命令)"
    )

    args = parser.parse_args()

    if args.command == "list":
        list_rules(args.rules)
    elif args.command == "export":
        export_rules(args.rules, args.output)
    elif args.command == "add":
        if not all([args.rule_file, args.rule_id, args.category, args.article, args.risk_level]):
            print("错误：add 命令需要 --rule-file, --rule-id, --category, --article, --risk-level")
            sys.exit(1)

        new_rule = {
            "rule_id": args.rule_id,
            "category": args.category,
            "description": f"规则 {args.rule_id}",
            "version": "1.0.0",
            "effective_date": "2026-01-01",
            "condition": {},
            "action": {
                "article": args.article,
                "risk_level": args.risk_level
            }
        }
        add_rule(args.rule_file, new_rule, args.rules)


if __name__ == "__main__":
    main()