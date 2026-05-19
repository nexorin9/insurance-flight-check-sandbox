"""Rule evaluator for insurance flight check sandbox."""

from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from datetime import date, datetime

from src.engine.rule_loader import Rule, RuleLoader
from src.data.models import ChargeRecord


@dataclass
class Violation:
    """违规记录"""
    record: ChargeRecord
    rule: Rule
    risk_level: str
    rule_article: str
    description: str

    @property
    def violation_id(self) -> str:
        return f"{self.record.patient_id}_{self.rule.rule_id}"


@dataclass
class ConflictRule:
    """冲突规则"""
    record: ChargeRecord
    rules: List[Rule]
    conflict_note: str


def evaluate_condition(condition: Dict, record: ChargeRecord) -> bool:
    """
    计算条件是否满足

    Args:
        condition: DSL条件字典
        record: 收费记录

    Returns:
        条件是否满足
    """
    field = condition.get("field")
    operator = condition.get("operator")
    value = condition.get("value")

    # 获取字段值
    record_dict = record.model_dump()
    field_value = record_dict.get(field)

    # 处理日期字段
    if field == "order_date" and isinstance(field_value, (date, datetime)):
        field_value = field_value.isoformat()

    # 根据操作符判断
    if operator == "equals":
        return field_value == value
    elif operator == "not_equals":
        return field_value != value
    elif operator == "in":
        return field_value in value
    elif operator == "not_in":
        return field_value not in value
    elif operator == ">":
        return field_value is not None and field_value > value
    elif operator == ">=":
        return field_value is not None and field_value >= value
    elif operator == "<":
        return field_value is not None and field_value < value
    elif operator == "<=":
        return field_value is not None and field_value <= value
    elif operator == "starts_with":
        return isinstance(field_value, str) and field_value.startswith(value)
    elif operator == "contains":
        return isinstance(field_value, str) and value in field_value
    elif operator == "before":
        return field_value is not None and field_value < value
    elif operator == "after":
        return field_value is not None and field_value > value
    elif operator == "between":
        # value is a list [start, end]
        if isinstance(value, list) and len(value) == 2:
            return field_value is not None and value[0] <= field_value <= value[1]
        return False
    elif operator == "weekend":
        # 检查是否周末 (对于日期字符串)
        if field_value and isinstance(field_value, str):
            try:
                d = datetime.fromisoformat(field_value)
                return d.weekday() >= 5  # 5=Saturday, 6=Sunday
            except:
                return False
        return False
    elif operator == "holiday":
        # 简化版：检查是否在已知节假日（这里用简单逻辑）
        # 实际实现可以从节假日配置中读取
        return False
    else:
        return False


def evaluate_rule(rule: Rule, record: ChargeRecord) -> Tuple[bool, Optional[str]]:
    """
    对单条记录评估单条规则

    Args:
        rule: 规则
        record: 收费记录

    Returns:
        (是否违规, 风险等级) - 若不违规则风险等级为None
    """
    condition = rule.condition

    # 评估条件
    if not evaluate_condition(condition, record):
        return False, None

    # 条件满足，执行action
    action = rule.action
    risk_level = action.get("risk_level", "low")
    return True, risk_level


def evaluate_rules(
    records: List[ChargeRecord],
    rules: List[Rule]
) -> List[Violation]:
    """
    对多条记录评估多条规则

    Args:
        records: 收费记录列表
        rules: 规则列表

    Returns:
        违规记录列表
    """
    violations = []
    seen_violations = set()  # 用于去重

    for record in records:
        for rule in rules:
            is_violated, risk_level = evaluate_rule(rule, record)

            if is_violated:
                violation_id = f"{record.patient_id}_{rule.rule_id}"

                # 去重
                if violation_id in seen_violations:
                    continue
                seen_violations.add(violation_id)

                violation = Violation(
                    record=record,
                    rule=rule,
                    risk_level=risk_level,
                    rule_article=rule.action.get("rule_article", ""),
                    description=rule.action.get("description", "")
                )
                violations.append(violation)

    return violations


def check_conflicts(violations: List[Violation]) -> List[ConflictRule]:
    """
    检测冲突规则

    当同一条记录触发多条规则且结论矛盾时（如同时触发两条 high 风险但条款相互排斥），
    输出冲突规则列表供人工判断
    """
    # 按记录分组
    record_violations: Dict[str, List[Violation]] = {}
    for v in violations:
        key = v.record.patient_id
        if key not in record_violations:
            record_violations[key] = []
        record_violations[key].append(v)

    conflicts = []
    for patient_id, viols in record_violations.items():
        if len(viols) < 2:
            continue

        # 检查是否有风险等级相同但条款相互排斥的情况
        # 这里简化处理：只要同一条记录触发多条规则就标记为需要关注
        high_risk = [v for v in viols if v.risk_level == "high"]
        if len(high_risk) > 1:
            # 存在多条高风险规则，可能冲突
            conflict = ConflictRule(
                record=viols[0].record,
                rules=[v.rule for v in viols],
                conflict_note=f"记录 {patient_id} 同时触发 {len(viols)} 条规则，其中 {len(high_risk)} 条为高风险"
            )
            conflicts.append(conflict)

    return conflicts


class RuleEvaluator:
    """规则求值引擎"""

    def __init__(self, rules_dir: str = "rules"):
        self.rule_loader = RuleLoader(rules_dir)
        self.rules: List[Rule] = []

    def load_rules(self):
        """加载规则"""
        self.rules = self.rule_loader.load_rules()

    def evaluate(self, records: List[ChargeRecord]) -> List[Violation]:
        """对记录进行规则评估"""
        if not self.rules:
            self.load_rules()
        return evaluate_rules(records, self.rules)

    def evaluate_with_conflicts(self, records: List[ChargeRecord]) -> Tuple[List[Violation], List[ConflictRule]]:
        """对记录进行规则评估并检测冲突"""
        violations = self.evaluate(records)
        conflicts = check_conflicts(violations)
        return violations, conflicts


def check_records(records: List[ChargeRecord], rules: List[Rule]) -> List[Violation]:
    """便捷函数：检查记录是否违规"""
    return evaluate_rules(records, rules)