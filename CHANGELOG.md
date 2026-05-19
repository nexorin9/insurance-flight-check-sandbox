# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-05-19

### Added
- Initial release of Insurance Flight Check Sandbox
- CSV data parser for reading charge records
- JSON DSL rule engine with support for drug indications, charge mapping, and service compliance
- Rule conflict detector for identifying contradictory rules
- LLM suggestion generator with degradation fallback
- PDF report generator with risk level color coding
- CLI tools: `run_check.py` and `rule_manager.py`
- Comprehensive unit tests (64 tests)
- Sample data with 52 records for demo

### Features
- Offline operation - data never leaves the department
- Rule version tracking
- Local rule management CLI
- Markdown export for rules review