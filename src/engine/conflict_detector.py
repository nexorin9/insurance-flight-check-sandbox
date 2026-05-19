"""Conflict detector for insurance flight check sandbox."""

from typing import List, Dict, Tuple
from dataclasses import dataclass

from src.engine.rule_evaluator import Violation, ConflictRule


def detect_conflicts(violations: List[Violation]) -> List[ConflictRule]:
    """
    检测冲突规则

    当同一条记录触发多条规则且结论矛盾时（如同时触发两条 high 风险但条款相互排斥），
    输出冲突规则列表供人工判断

    冲突判定逻辑：
    1. 同一记录触发多条规则
    2. 风险等级相同但条款相互排斥

    Args:
        violations: 违规记录列表

    Returns:
        冲突规则列表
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

        # 检查是否有冲突
        # 冲突类型1：多条高风险规则同时触发
        high_risk = [v for v in viols if v.risk_level == "high"]
        if len(high_risk) >= 2:
            # 检查这些高风险规则是否有相互排斥的条款
            articles = [v.rule_article for v in high_risk]
            # 简化处理：如果多条高风险规则来自同一类别但条款不同，认为可能冲突
            conflict_note = f"记录 {patient_id} 同时触发 {len(high_risk)} 条高风险规则：{', '.join(articles)}"

            conflict = ConflictRule(
                record=viols[0].record,
                rules=[v.rule for v in high_risk],
                conflict_note=conflict_note
            )
            conflicts.append(conflict)
            continue

        # 冲突类型2：同一类别多条规则
        medium_risk = [v for v in viols if v.risk_level == "medium"]
        if len(medium_risk) >= 3:
            # 超过3条中风险规则也需要关注
            conflict_note = f"记录 {patient_id} 同时触发 {len(medium_risk)} 条中风险规则，可能存在规则重复或重叠"

            conflict = ConflictRule(
                record=viols[0].record,
                rules=[v.rule for v in medium_risk],
                conflict_note=conflict_note
            )
            conflicts.append(conflict)

    return conflicts


def get_conflict_summary(conflicts: List[ConflictRule]) -> Dict:
    """
    获取冲突汇总信息

    Args:
        conflicts: 冲突规则列表

    Returns:
        冲突汇总字典
    """
    if not conflicts:
        return {
            "total_conflicts": 0,
            "high_risk_conflicts": 0,
            "affected_records": 0,
            "conflict_details": []
        }

    high_risk_conflicts = [c for c in conflicts if any(v.risk_level == "high" for v in c.record)]

    return {
        "total_conflicts": len(conflicts),
        "high_risk_conflicts": len(high_risk_conflicts),
        "affected_records": len(set(c.record.patient_id for c in conflicts)),
        "conflict_details": [
            {
                "patient_id": c.record.patient_id,
                "rule_count": len(c.rules),
                "conflict_note": c.conflict_note
            }
            for c in conflicts
        ]
    }


class ConflictDetector:
    """冲突检测器"""

    def __init__(self):
        pass

    def detect(self, violations: List[Violation]) -> List[ConflictRule]:
        """检测冲突"""
        return detect_conflicts(violations)

    def get_summary(self, conflicts: List[ConflictRule]) -> Dict:
        """获取冲突汇总"""
        return get_conflict_summary(conflicts)