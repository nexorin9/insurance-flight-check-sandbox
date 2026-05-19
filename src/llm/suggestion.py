"""LLM suggestion generator for insurance flight check sandbox."""

import os
import json
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

import httpx

from src.engine.rule_evaluator import Violation


@dataclass
class SuggestionResult:
    """整改建议结果"""
    violation_id: str
    suggestion: str
    success: bool
    error: Optional[str] = None


class LLMSuggestionGenerator:
    """LLM 整改建议生成器（辅助，非核心判别）"""

    def __init__(self, api_endpoint: Optional[str] = None, api_key: Optional[str] = None):
        """
        初始化 LLM 生成器

        Args:
            api_endpoint: LLM API 端点，若为 None 则使用环境变量或默认值
            api_key: API 密钥，若为 None 则使用环境变量
        """
        self.api_endpoint = api_endpoint or os.environ.get(
            "LLM_API_ENDPOINT",
            "https://api.example.com/v1/chat/completions"
        )
        self.api_key = api_key or os.environ.get("LLM_API_KEY", "dummy-key")
        self.model = os.environ.get("LLM_MODEL", "gpt-4o-mini")
        self._available = True  # 假设默认可用，会在首次调用时验证

    def is_available(self) -> bool:
        """检查 LLM API 是否可用"""
        try:
            # 简单的连通性检查
            with httpx.Client(timeout=5.0) as client:
                response = client.get(
                    self.api_endpoint.replace("/chat/completions", "/models"),
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return response.status_code in (200, 401, 403)  # 401/403 说明服务可达
        except Exception:
            return False

    def _build_prompt(self, violation: Violation) -> str:
        """
        构造整改建议 prompt

        Args:
            violation: 违规记录

        Returns:
            prompt 字符串
        """
        record = violation.record
        rule = violation.rule

        prompt = f"""您是一位医保管理专家，请为以下违规记录生成整改建议。

## 违规记录
- 患者ID（脱敏）：{record.patient_id}
- 收费项目编码：{record.charge_item_code}
- 药品编码：{record.drug_code or '无'}
- 开单日期：{record.order_date}
- 数量：{record.quantity}

## 违规规则
- 规则ID：{rule.rule_id}
- 风险等级：{violation.risk_level}
- 条款索引：{violation.rule_article}
- 违规描述：{violation.description}

## 要求
1. 整改建议应具体、可操作，便于科室执行
2. 语言应符合国内医院医保办工作习惯，使用中性专业表述
3. 仅输出整改建议内容，不要额外的解释或说明
4. 建议应包含：问题分析、整改措施、预防建议

请生成整改建议：
"""
        return prompt

    def _call_llm_api(self, prompt: str) -> tuple[bool, str]:
        """
        调用 LLM API

        Args:
            prompt: 输入提示

        Returns:
            (是否成功, 响应内容或错误信息)
        """
        if not self._available:
            return False, "LLM API 不可用"

        try:
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "您是一位专业的医保管理专家。"},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3,
                "max_tokens": 500
            }

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    self.api_endpoint,
                    headers=headers,
                    json=payload
                )

                if response.status_code == 200:
                    result = response.json()
                    content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                    return True, content
                else:
                    return False, f"API 返回错误: {response.status_code}"

        except httpx.TimeoutException:
            return False, "API 调用超时"
        except httpx.ConnectError:
            self._available = False
            return False, "API 端点不可达"
        except Exception as e:
            return False, f"API 调用异常: {str(e)}"

    def generate_single(self, violation: Violation) -> SuggestionResult:
        """
        为单条违规记录生成整改建议

        Args:
            violation: 违规记录

        Returns:
            整改建议结果
        """
        prompt = self._build_prompt(violation)
        success, content = self._call_llm_api(prompt)

        if success:
            return SuggestionResult(
                violation_id=violation.violation_id,
                suggestion=content.strip(),
                success=True
            )
        else:
            # 降级：返回空字符串，不阻塞主流程
            return SuggestionResult(
                violation_id=violation.violation_id,
                suggestion="",
                success=False,
                error=content
            )

    def generate_batch(self, violations: List[Violation]) -> List[SuggestionResult]:
        """
        批量生成整改建议

        Args:
            violations: 违规记录列表

        Returns:
            整改建议结果列表
        """
        results = []
        for v in violations:
            result = self.generate_single(v)
            results.append(result)

            # 批量调用时间歇，避免过于频繁
            if len(results) % 10 == 0:
                import time
                time.sleep(0.5)

        return results


def generate_suggestions(violations: List[Violation], **kwargs) -> List[SuggestionResult]:
    """
    便捷函数：批量生成整改建议

    Args:
        violations: 违规记录列表
        **kwargs: 传递给 LLMSuggestionGenerator 的参数

    Returns:
        整改建议结果列表
    """
    generator = LLMSuggestionGenerator(**kwargs)
    return generator.generate_batch(violations)