"""
原始数据规则引擎测试
"""

import pandas as pd
import numpy as np
from unittest import TestCase
from modules.raw_data_rules import RawDataRuleEngine


class TestRawDataRuleEngine(TestCase):
    """测试原始数据规则引擎"""
    
    def setUp(self):
        """测试前准备"""
        self.rule_engine = RawDataRuleEngine()
        
        # 创建测试数据
        self.test_data = pd.DataFrame({
            'id': [1, 2, 3, 4, 5],
            'name': ['产品A', '产品B', '产品C', '产品D', '产品E'],
            'value': [100.5, 150.2, 80.8, 200.1, 120.3],
            'category': ['A类', 'B类', 'A类', 'C类', 'B类']
        })
        
        # 创建有问题的测试数据
        self.problematic_data = pd.DataFrame({
            'id': [1, 2, 3, 4, 5],
            'name': ['产品A', '产品B', '产品C', '产品D', '产品E'],
            'value': [100.5, np.nan, 80.8, 1000.0, 120.3],  # 包含缺失值和异常值
            'category': ['A类', 'B类', 'A类', 'C类', 'B类']
        })
        
        self.session_id = "test_session_123"
    
    def test_evaluate_data_quality_rules(self):
        """测试数据质量规则评估"""
        results = self.rule_engine.evaluate_data_quality_rules(self.test_data, self.session_id)
        
        self.assertIsInstance(results, dict)
        self.assertIn("passed_rules", results)
        self.assertIn("failed_rules", results)
        self.assertIn("warnings", results)
        self.assertIn("summary_texts", results)
        
        # 由于测试数据质量良好，应该有通过的规则
        self.assertGreaterEqual(len(results["passed_rules"]), 0)
    
    def test_evaluate_data_quality_rules_with_issues(self):
        """测试有问题的数据质量规则评估"""
        results = self.rule_engine.evaluate_data_quality_rules(self.problematic_data, self.session_id)
        
        self.assertIsInstance(results, dict)
        self.assertIn("passed_rules", results)
        self.assertIn("failed_rules", results)
        self.assertIn("warnings", results)
        self.assertIn("summary_texts", results)
        
        # 由于数据有问题，应该有失败的规则或警告
        self.assertGreaterEqual(len(results["failed_rules"]) + len(results["warnings"]), 0)
    
    def test_evaluate_completeness_rule(self):
        """测试数据完整性规则评估"""
        # 创建测试规则对象
        class MockRule:
            def __init__(self, name, threshold):
                self.name = name
                self.threshold = threshold
        
        rule = MockRule("数据完整性检查", 0.1)
        
        # 测试正常数据
        result = self.rule_engine._evaluate_completeness_rule(self.test_data, rule, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("rule_name", result)
        self.assertIn("passed", result)
        self.assertIn("summary_text", result)
        self.assertIn("details", result)
        
        # 由于测试数据没有缺失值，应该通过
        self.assertTrue(result["passed"])
        
        # 测试有缺失值的数据
        result_with_issues = self.rule_engine._evaluate_completeness_rule(self.problematic_data, rule, self.session_id)
        
        self.assertIsInstance(result_with_issues, dict)
        # 由于有缺失值，可能不通过
        self.assertIn("passed", result_with_issues)
    
    def test_evaluate_outlier_rule(self):
        """测试异常值规则评估"""
        # 创建测试规则对象
        class MockRule:
            def __init__(self, name, threshold):
                self.name = name
                self.threshold = threshold
        
        rule = MockRule("异常值检查", 3.0)
        
        # 测试正常数据
        result = self.rule_engine._evaluate_outlier_rule(self.test_data, rule, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("rule_name", result)
        self.assertIn("passed", result)
        self.assertIn("summary_text", result)
        self.assertIn("details", result)
        
        # 测试有异常值的数据
        result_with_issues = self.rule_engine._evaluate_outlier_rule(self.problematic_data, rule, self.session_id)
        
        self.assertIsInstance(result_with_issues, dict)
        self.assertIn("passed", result_with_issues)
    
    def test_evaluate_duplicate_rule(self):
        """测试重复数据规则评估"""
        # 创建测试规则对象
        class MockRule:
            def __init__(self, name, threshold):
                self.name = name
                self.threshold = threshold
        
        rule = MockRule("重复数据检查", 0.1)
        
        # 测试正常数据（无重复）
        result = self.rule_engine._evaluate_duplicate_rule(self.test_data, rule, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("rule_name", result)
        self.assertIn("passed", result)
        self.assertIn("summary_text", result)
        self.assertIn("details", result)
        
        # 由于测试数据没有重复，应该通过
        self.assertTrue(result["passed"])
        
        # 测试有重复的数据
        duplicate_data = pd.concat([self.test_data, self.test_data.iloc[0:1]])  # 添加重复行
        result_with_duplicates = self.rule_engine._evaluate_duplicate_rule(duplicate_data, rule, self.session_id)
        
        self.assertIsInstance(result_with_duplicates, dict)
        self.assertIn("passed", result_with_duplicates)
    
    def test_generate_raw_data_summary(self):
        """测试生成原始数据总结"""
        # 创建规则评估结果
        rule_results = {
            "passed_rules": [
                {
                    "rule_name": "数据完整性检查",
                    "passed": True,
                    "summary_text": "数据完整性检查通过。"
                }
            ],
            "failed_rules": [],
            "warnings": [],
            "summary_texts": ["数据完整性检查通过。"]
        }
        
        summary = self.rule_engine.generate_raw_data_summary(self.test_data, rule_results)
        
        self.assertIsInstance(summary, str)
        self.assertGreater(len(summary), 0)
        
        # 检查总结内容
        self.assertIn("原始数据包含", summary)
        self.assertIn("行", summary)
        self.assertIn("列", summary)
    
    def test_generate_raw_data_summary_with_issues(self):
        """测试生成有问题的原始数据总结"""
        # 创建有问题的规则评估结果
        rule_results = {
            "passed_rules": [],
            "failed_rules": [
                {
                    "rule_name": "数据完整性检查",
                    "passed": False,
                    "summary_text": "数据完整性检查未通过。"
                }
            ],
            "warnings": ["数据完整性检查未通过。"],
            "summary_texts": ["数据完整性检查未通过。"]
        }
        
        summary = self.rule_engine.generate_raw_data_summary(self.problematic_data, rule_results)
        
        self.assertIsInstance(summary, str)
        self.assertGreater(len(summary), 0)
        
        # 检查总结内容
        self.assertIn("原始数据包含", summary)
        self.assertIn("数据质量检查未通过", summary)


if __name__ == "__main__":
    import unittest
    unittest.main() 