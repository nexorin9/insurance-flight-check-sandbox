"""Tests for rule loader."""

import pytest
import json
import tempfile
import os
from pathlib import Path

from src.engine.rule_loader import RuleLoader, Rule, load_rules_from_directory


class TestRuleLoader:
    """Test rule loader functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.rules_dir = os.path.join(self.temp_dir, "rules")
        os.makedirs(self.rules_dir)

        # Create sample rule files
        drug_rules = {
            "category": "drug_indications",
            "rules": [
                {
                    "rule_id": "D-001",
                    "condition": {"field": "drug_code", "operator": "equals", "value": "D001"},
                    "action": {"risk_level": "high", "rule_article": "J-001", "description": "Test rule"}
                }
            ]
        }
        with open(os.path.join(self.rules_dir, "drug_indications.json"), "w", encoding="utf-8") as f:
            json.dump(drug_rules, f)

        charge_rules = {
            "category": "charge_mapping",
            "rules": [
                {
                    "rule_id": "C-001",
                    "condition": {"field": "charge_item_code", "operator": "equals", "value": "C001"},
                    "action": {"risk_level": "medium", "rule_article": "M-001", "description": "Test rule"}
                }
            ]
        }
        with open(os.path.join(self.rules_dir, "charge_mapping.json"), "w", encoding="utf-8") as f:
            json.dump(charge_rules, f)

    def teardown_method(self):
        """Clean up temp files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_load_single_category(self):
        """Test loading rules from a single category."""
        loader = RuleLoader(self.rules_dir)
        rules = loader.load_rules("drug_indications")

        assert len(rules) == 1
        assert rules[0].rule_id == "D-001"
        assert rules[0].category == "drug_indications"

    def test_load_all_categories(self):
        """Test loading all rule categories."""
        loader = RuleLoader(self.rules_dir)
        rules = loader.load_rules()

        assert len(rules) == 2

    def test_get_rule_by_id(self):
        """Test getting a rule by its ID."""
        loader = RuleLoader(self.rules_dir)
        loader.load_rules()

        rule = loader.get_rule_by_id("D-001")
        assert rule is not None
        assert rule.rule_id == "D-001"

        rule = loader.get_rule_by_id("NONEXISTENT")
        assert rule is None

    def test_list_rules(self):
        """Test listing rule summaries."""
        loader = RuleLoader(self.rules_dir)
        loader.load_rules()

        summaries = loader.list_rules()
        assert len(summaries) == 2

        summaries = loader.list_rules("drug_indications")
        assert len(summaries) == 1
        assert summaries[0]["rule_id"] == "D-001"

    def test_load_rules_from_directory(self):
        """Test convenience function for loading rules."""
        rules = load_rules_from_directory(self.rules_dir)
        assert len(rules) == 2

    def test_missing_rule_file(self):
        """Test loading from non-existent category."""
        loader = RuleLoader(self.rules_dir)
        rules = loader.load_rules("nonexistent_category")
        assert rules == []

    def test_rule_caching(self):
        """Test that rules are cached."""
        loader = RuleLoader(self.rules_dir)

        # Load twice
        rules1 = loader.load_rules("drug_indications")
        rules2 = loader.load_rules("drug_indications")

        # Should return same object from cache
        assert rules1 == rules2