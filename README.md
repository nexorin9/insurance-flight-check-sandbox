# Insurance Flight Check Sandbox（医保飞行检查自检沙盘）

本工具用于帮助科室在接到飞检通知后进行离线自检，完全模拟医保飞行检查场景下的规则判别逻辑，数据不离开科室环境。

## 核心功能

- **CSV 数据解析**：读取科室脱敏收费记录，转换为结构化数据
- **规则引擎**：基于 JSON DSL 的医保规则知识库，支持药品适应证、收费项目映射、服务合规等规则
- **规则冲突检测**：当同一条记录触发多条矛盾规则时，输出冲突规则列表供人工判断
- **LLM 整改建议**：为违规记录生成整改建议文本（辅助功能，支持降级）
- **PDF 报告生成**：输出带有风险等级分色标注的自检报告，支持签字存档

## 适用岗位

- **科室主任**：查看自检结果，做出整改决策
- **医保办科员**：执行日常自检操作，维护规则知识库

## 触发场景

- 接到飞检通知后 1 周内自检
- 季度例行自检

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行演示模式

```bash
python scripts/run_check.py --demo
```

### 使用自定义数据

```bash
python scripts/run_check.py --input data/your_data.csv --output data/your_report.pdf
```

### 生成 PDF 报告

```bash
python scripts/run_check.py --demo --pdf data/report.pdf
```

## 使用方法

### 基本用法

```bash
# 使用样例数据运行
python scripts/run_check.py --demo

# 使用自定义 CSV 文件
python scripts/run_check.py --input data/sample_charges.csv

# 输出 JSON 格式结果
python scripts/run_check.py --input data/sample_charges.csv --output data/result.json

# 生成 PDF 报告
python scripts/run_check.py --input data/sample_charges.csv --pdf data/report.pdf

# 查看详细违规信息
python scripts/run_check.py --demo --verbose
```

### 规则管理

```bash
# 查看所有规则
python scripts/rule_manager.py list

# 导出规则为 Markdown
python scripts/rule_manager.py export --output rules.md

# 添加新规则
python scripts/rule_manager.py add \
  --rule-file drug_indications.json \
  --rule-id J-2026-001 \
  --category drug_indications \
  --article J-2026-001 \
  --risk-level high
```

## 数据格式

输入 CSV 需包含以下字段（均应脱敏）：

| 字段 | 说明 | 示例 |
|------|------|------|
| patient_id | 患者脱敏ID | P_123456 |
| charge_item_code | 收费项目代码 | C_001 |
| drug_code | 药品代码（如有） | D_045 |
| order_date | 医嘱日期 | 2024-01-15 |
| quantity | 数量 | 5 |

## 规则维护

规则以 JSON 格式存放在 `rules/` 目录下：

- `drug_indications.json`：药品适应证规则
- `charge_mapping.json`：收费项目映射规则
- `service_compliance.json`：服务项目合规规则

使用 `python scripts/rule_manager.py list` 查看当前规则列表。

### 规则格式

```json
{
  "rule_id": "J-2023-001",
  "category": "drug_indications",
  "version": "1.0",
  "effective_date": "2024-01-01",
  "condition": {
    "field": "drug_code",
    "operator": "equals",
    "value": "D001"
  },
  "action": {
    "risk_level": "high",
    "rule_article": "J-2023-001",
    "description": "中药注射剂超适应证使用"
  }
}
```

### 支持的操作符

- `equals`：精确匹配
- `in`：在列表中
- `greater_than`：大于
- `less_than`：小于
- `starts_with`：前缀匹配
- `between`：范围（需要 value 为 [min, max]）
- `weekend`：周末检查

## 项目结构

```
insurance-flight-check-sandbox/
├── data/              # 数据目录
├── src/
│   ├── data/         # 数据模型与解析
│   ├── engine/        # 规则引擎
│   ├── llm/          # LLM 整改建议
│   └── output/        # PDF 报告生成
├── rules/             # 规则知识库
├── scripts/           # CLI 脚本
├── tests/             # 单元测试
├── README.md
├── requirements.txt
└── .gitignore
```

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定模块测试
pytest tests/test_rule_evaluator.py -v

# 生成覆盖率报告
pytest tests/ --cov=src --cov-report=html
```

## License

MIT

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |