"""Rule loader for insurance flight check sandbox."""

import json
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import date


@dataclass
class Rule:
    """医保规则数据模型"""
    rule_id: str
    category: str  # drug_indications / charge_mapping / service_compliance
    condition: Dict  # DSL condition: {"field": str, "operator": str, "value": any}
    action: Dict     # action: {"risk_level": str, "rule_article": str, "description": str}
    version: str = "1.0"
    effective_date: Optional[str] = None


class RuleLoader:
    """规则加载器"""

    def __init__(self, rules_dir: str = "rules"):
        self.rules_dir = Path(rules_dir)
        self._rules_cache: Dict[str, List[Rule]] = {}

    def load_rules(self, category: Optional[str] = None) -> List[Rule]:
        """
        加载规则库

        Args:
            category: 可选，按类别加载（drug_indications/charge_mapping/service_compliance）

        Returns:
            Rule列表
        """
        if category:
            return self._load_category(category)
        else:
            # 加载所有类别
            all_rules = []
            for cat in ["drug_indications", "charge_mapping", "service_compliance"]:
                all_rules.extend(self._load_category(cat))
            return all_rules

    def _load_category(self, category: str) -> List[Rule]:
        """加载指定类别的规则"""
        if category in self._rules_cache:
            return self._rules_cache[category]

        rules_file = self.rules_dir / f"{category}.json"
        if not rules_file.exists():
            return []

        with open(rules_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        rules = []
        for item in data.get("rules", []):
            rule = Rule(
                rule_id=item["rule_id"],
                category=category,
                condition=item["condition"],
                action=item["action"],
                version=item.get("version", "1.0"),
                effective_date=item.get("effective_date")
            )
            rules.append(rule)

        self._rules_cache[category] = rules
        return rules

    def get_rule_by_id(self, rule_id: str) -> Optional[Rule]:
        """根据rule_id查找规则"""
        all_rules = self.load_rules()
        for rule in all_rules:
            if rule.rule_id == rule_id:
                return rule
        return None

    def list_rules(self, category: Optional[str] = None) -> List[Dict]:
        """列出规则摘要（用于CLI）"""
        rules = self.load_rules(category)
        result = []
        for rule in rules:
            result.append({
                "rule_id": rule.rule_id,
                "category": rule.category,
                "version": rule.version,
                "effective_date": rule.effective_date,
                "risk_level": rule.action.get("risk_level", "unknown"),
                "description": rule.action.get("description", "")
            })
        return result


def load_rules_from_directory(rules_dir: str = "rules") -> List[Rule]:
    """便捷函数：从目录加载所有规则"""
    loader = RuleLoader(rules_dir)
    return loader.load_rules()