# Insurance Flight Check Sandbox

A tool to help departments perform offline self-inspection upon receiving flight inspection notices, fully simulating the rule-based judgment logic of medical insurance flight inspections, with data remaining within the department environment.

## Core Features

- **CSV Data Parsing**: Reads department's desensitized charge records and converts them to structured data
- **Rule Engine**: Medical insurance rule knowledge base based on JSON DSL, supporting rules for drug indications, charge item mapping, and service compliance
- **Rule Conflict Detection**: When a single record triggers multiple contradictory rules, outputs a list of conflicting rules for manual review
- **LLM Remediation Suggestions**: Generates remediation suggestion text for non-compliant records (auxiliary function, supports degradation)
- **PDF Report Generation**: Outputs self-inspection reports with risk level color-coded annotations, suitable for signature and archiving

## Target Users

- **Department Director**: Review self-inspection results and make remediation decisions
- **Medical Insurance Office Staff**: Perform routine self-inspection operations and maintain the rule knowledge base

## Trigger Scenarios

- Self-inspection within 1 week after receiving flight inspection notice
- Quarterly routine self-inspection

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Demo Mode

```bash
python scripts/run_check.py --demo
```

### Use Custom Data

```bash
python scripts/run_check.py --input data/your_data.csv --output data/your_report.pdf
```

### Generate PDF Report

```bash
python scripts/run_check.py --demo --pdf data/report.pdf
```

## Usage

### Basic Usage

```bash
# Run with sample data
python scripts/run_check.py --demo

# Use custom CSV file
python scripts/run_check.py --input data/sample_charges.csv

# Output JSON format results
python scripts/run_check.py --input data/sample_charges.csv --output data/result.json

# Generate PDF report
python scripts/run_check.py --input data/sample_charges.csv --pdf data/report.pdf

# View detailed violation information
python scripts/run_check.py --demo --verbose
```

### Rule Management

```bash
# View all rules
python scripts/rule_manager.py list

# Export rules as Markdown
python scripts/rule_manager.py export --output rules.md

# Add new rule
python scripts/rule_manager.py add \
  --rule-file drug_indications.json \
  --rule-id J-2026-001 \
  --category drug_indications \
  --article J-2026-001 \
  --risk-level high
```

## Data Format

Input CSV must contain the following fields (all should be desensitized):

| Field | Description | Example |
|-------|-------------|---------|
| patient_id | Patient desensitized ID | P_123456 |
| charge_item_code | Charge item code | C_001 |
| drug_code | Drug code (if applicable) | D_045 |
| order_date | Order date | 2024-01-15 |
| quantity | Quantity | 5 |

## Rule Maintenance

Rules are stored in JSON format under the `rules/` directory:

- `drug_indications.json`: Drug indication rules
- `charge_mapping.json`: Charge item mapping rules
- `service_compliance.json`: Service item compliance rules

Use `python scripts/rule_manager.py list` to view the current rule list.

### Rule Format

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
    "description": "Traditional Chinese medicine injection used beyond indications"
  }
}
```

### Supported Operators

- `equals`: Exact match
- `in`: In list
- `greater_than`: Greater than
- `less_than`: Less than
- `starts_with`: Prefix match
- `between`: Range (requires value as [min, max])
- `weekend`: Weekend check

## Project Structure

```
insurance-flight-check-sandbox/
├── data/              # Data directory
├── src/
│   ├── data/         # Data models and parsing
│   ├── engine/        # Rule engine
│   ├── llm/          # LLM remediation suggestions
│   └── output/        # PDF report generation
├── rules/             # Rule knowledge base
├── scripts/           # CLI scripts
├── tests/             # Unit tests
├── README.md
├── requirements.txt
└── .gitignore
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific module tests
pytest tests/test_rule_evaluator.py -v

# Generate coverage report
pytest tests/ --cov=src --cov-report=html
```

## License

MIT

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
