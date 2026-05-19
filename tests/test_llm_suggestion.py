"""Tests for LLM suggestion module."""

import pytest
from unittest.mock import patch, MagicMock
from datetime import date

from src.llm.suggestion import (
    LLMSuggestionGenerator,
    generate_suggestions,
    SuggestionResult
)
from src.data.models import ChargeRecord
from src.engine.rule_loader import Rule
from src.engine.rule_evaluator import Violation


@pytest.fixture
def sample_violation():
    """创建样例违规记录"""
    record = ChargeRecord(
        patient_id="P_123456",
        charge_item_code="C001",
        drug_code="D001",
        order_date=date(2024, 6, 15),
        quantity=5
    )
    rule = Rule(
        rule_id="D-2023-001",
        category="drug_indications",
        condition={"field": "drug_code", "operator": "starts_with", "value": "D001"},
        action={
            "risk_level": "high",
            "rule_article": "J-2023-003",
            "description": "中药注射剂超适应证使用"
        }
    )
    return Violation(
        record=record,
        rule=rule,
        risk_level="high",
        rule_article="J-2023-003",
        description="中药注射剂超适应证使用"
    )


class TestSuggestionResult:
    """测试 SuggestionResult 数据类"""

    def test_suggestion_result_creation(self):
        """测试 SuggestionResult 创建"""
        result = SuggestionResult(
            violation_id="P_123456_D-2023-001",
            suggestion="建议立即停止使用该药品",
            success=True
        )
        assert result.violation_id == "P_123456_D-2023-001"
        assert result.suggestion == "建议立即停止使用该药品"
        assert result.success is True
        assert result.error is None

    def test_suggestion_result_with_error(self):
        """测试带错误的 SuggestionResult"""
        result = SuggestionResult(
            violation_id="P_123456_D-2023-001",
            suggestion="",
            success=False,
            error="API 调用超时"
        )
        assert result.success is False
        assert result.error == "API 调用超时"


class TestLLMSuggestionGenerator:
    """测试 LLM 整改建议生成器"""

    def test_generator_init(self):
        """测试生成器初始化"""
        generator = LLMSuggestionGenerator()
        assert generator.api_endpoint is not None
        assert generator.api_key is not None
        assert generator.model is not None

    def test_generator_with_custom_endpoint(self):
        """测试自定义端点"""
        generator = LLMSuggestionGenerator(
            api_endpoint="https://custom.example.com/api",
            api_key="custom-key"
        )
        assert generator.api_endpoint == "https://custom.example.com/api"
        assert generator.api_key == "custom-key"

    def test_build_prompt(self, sample_violation):
        """测试 prompt 构造"""
        generator = LLMSuggestionGenerator()
        prompt = generator._build_prompt(sample_violation)

        assert "P_123456" in prompt
        assert "C001" in prompt
        assert "D001" in prompt
        assert "high" in prompt
        assert "J-2023-003" in prompt
        assert "中药注射剂超适应证使用" in prompt

    @patch("httpx.Client")
    def test_call_llm_api_success(self, mock_client, sample_violation):
        """测试成功的 LLM API 调用"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [
                {"message": {"content": "建议立即整改"}}
            ]
        }
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        generator = LLMSuggestionGenerator()
        success, content = generator._call_llm_api("测试 prompt")

        assert success is True
        assert "建议立即整改" in content

    @patch("httpx.Client")
    def test_call_llm_api_error(self, mock_client):
        """测试 LLM API 错误响应"""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        generator = LLMSuggestionGenerator()
        success, content = generator._call_llm_api("测试 prompt")

        assert success is False
        assert "500" in content

    @patch("httpx.Client")
    def test_generate_single_success(self, mock_client, sample_violation):
        """测试生成单条整改建议（成功）"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [
                {"message": {"content": "建议立即整改该违规行为"}}
            ]
        }
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        generator = LLMSuggestionGenerator()
        result = generator.generate_single(sample_violation)

        assert result.success is True
        assert "建议立即整改" in result.suggestion
        assert result.violation_id == sample_violation.violation_id

    @patch("httpx.Client")
    def test_generate_single_degradation(self, mock_client, sample_violation):
        """测试生成单条整改建议（降级）"""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        generator = LLMSuggestionGenerator()
        result = generator.generate_single(sample_violation)

        # 降级时应返回空字符串，不阻塞主流程
        assert result.success is False
        assert result.suggestion == ""  # 关键：降级返回空字符
        assert result.error is not None

    @patch("httpx.Client")
    def test_generate_batch(self, mock_client, sample_violation):
        """测试批量生成"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [
                {"message": {"content": "建议整改"}}
            ]
        }
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        generator = LLMSuggestionGenerator()
        results = generator.generate_batch([sample_violation])

        assert len(results) == 1
        assert results[0].success is True


class TestGenerateSuggestionsFunction:
    """测试便捷函数"""

    @patch("httpx.Client")
    def test_generate_suggestions(self, mock_client, sample_violation):
        """测试便捷函数"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [
                {"message": {"content": "建议整改"}}
            ]
        }
        mock_client.return_value.__enter__.return_value.post.return_value = mock_response

        results = generate_suggestions([sample_violation])
        assert len(results) == 1
        assert results[0].success is True