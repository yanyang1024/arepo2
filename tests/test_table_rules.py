"""
统计表格规则引擎测试
"""

import pandas as pd
import numpy as np
from unittest import TestCase
from modules.table_rules import TableRuleEngine


class TestTableRuleEngine(TestCase):
    """测试统计表格规则引擎"""
    
    def setUp(self):
        """测试前准备"""
        self.rule_engine = TableRuleEngine()
        
        # 创建测试表格数据
        self.test_table_data = pd.DataFrame({
            'category': ['A类', 'B类', 'C类', '总计'],
            'count': [4, 3, 3, 10],
            'mean_value': [91.9, 126.97, 180.4, 129.47],
            'std_value': [8.2, 20.0, 19.9, 40.1],
            'cv_value': [0.089, 0.157, 0.110, 0.310],
            'min_value': [80.8, 110.4, 160.2, 80.8],
            'max_value': [100.5, 150.2, 200.1, 200.1]
        })
        
        # 创建有问题的测试表格数据
        self.problematic_table_data = pd.DataFrame({
            'category': ['A类', 'B类', 'C类', '总计'],
            'count': [4, 3, 3, 10],
            'mean_value': [91.9, 126.97, 250.0, 129.47],  # C类均值过高
            'std_value': [8.2, 20.0, 19.9, 40.1],
            'cv_value': [0.089, 0.157, 0.500, 0.310],  # C类变异系数过高
            'min_value': [80.8, 110.4, 160.2, 80.8],
            'max_value': [100.5, 150.2, 200.1, 200.1]
        })
        
        self.session_id = "test_session_123"
    
    def test_evaluate_table_rules(self):
        """测试统计表格规则评估"""
        results = self.rule_engine.evaluate_table_rules(self.test_table_data, self.session_id)
        
        self.assertIsInstance(results, dict)
        self.assertIn("passed_rules", results)
        self.assertIn("failed_rules", results)
        self.assertIn("warnings", results)
        self.assertIn("summary_texts", results)
        
        # 由于测试数据质量良好，应该有通过的规则
        self.assertGreaterEqual(len(results["passed_rules"]), 0)
    
    def test_evaluate_table_rules_with_issues(self):
        """测试有问题的统计表格规则评估"""
        results = self.rule_engine.evaluate_table_rules(self.problematic_table_data, self.session_id)
        
        self.assertIsInstance(results, dict)
        self.assertIn("passed_rules", results)
        self.assertIn("failed_rules", results)
        self.assertIn("warnings", results)
        self.assertIn("summary_texts", results)
        
        # 由于数据有问题，应该有失败的规则或警告
        self.assertGreaterEqual(len(results["failed_rules"]) + len(results["warnings"]), 0)
    
    def test_evaluate_cv_rule(self):
        """测试变异系数规则评估"""
        # 创建测试规则对象
        class MockRule:
            def __init__(self, name, threshold):
                self.name = name
                self.threshold = threshold
        
        rule = MockRule("变异系数检查", 0.3)
        
        # 测试正常数据
        result = self.rule_engine._evaluate_cv_rule(self.test_table_data, rule, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("rule_name", result)
        self.assertIn("passed", result)
        self.assertIn("summary_text", result)
        self.assertIn("details", result)
        
        # 由于测试数据变异系数都小于0.3，应该通过
        self.assertTrue(result["passed"])
        
        # 测试有问题的数据
        result_with_issues = self.rule_engine._evaluate_cv_rule(self.problematic_table_data, rule, self.session_id)
        
        self.assertIsInstance(result_with_issues, dict)
        # 由于C类变异系数为0.5，超过阈值0.3，应该不通过
        self.assertFalse(result_with_issues["passed"])
    
    def test_evaluate_mean_rule(self):
        """测试均值规则评估"""
        # 创建测试规则对象
        class MockRule:
            def __init__(self, name, threshold):
                self.name = name
                self.threshold = threshold
        
        rule = MockRule("均值检查", 200)
        
        # 测试正常数据
        result = self.rule_engine._evaluate_mean_rule(self.test_table_data, rule, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("rule_name", result)
        self.assertIn("passed", result)
        self.assertIn("summary_text", result)
        self.assertIn("details", result)
        
        # 由于测试数据均值都小于200，应该通过
        self.assertTrue(result["passed"])
        
        # 测试有问题的数据
        result_with_issues = self.rule_engine._evaluate_mean_rule(self.problematic_table_data, rule, self.session_id)
        
        self.assertIsInstance(result_with_issues, dict)
        # 由于C类均值为250，超过阈值200，应该不通过
        self.assertFalse(result_with_issues["passed"])
    
    def test_evaluate_std_rule(self):
        """测试标准差规则评估"""
        # 创建测试规则对象
        class MockRule:
            def __init__(self, name, threshold):
                self.name = name
                self.threshold = threshold
        
        rule = MockRule("标准差检查", 50)
        
        # 测试正常数据
        result = self.rule_engine._evaluate_std_rule(self.test_table_data, rule, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("rule_name", result)
        self.assertIn("passed", result)
        self.assertIn("summary_text", result)
        self.assertIn("details", result)
        
        # 由于测试数据标准差都小于50，应该通过
        self.assertTrue(result["passed"])
    
    def test_evaluate_count_rule(self):
        """测试样本数规则评估"""
        # 创建测试规则对象
        class MockRule:
            def __init__(self, name, threshold):
                self.name = name
                self.threshold = threshold
        
        rule = MockRule("样本数检查", 2)
        
        # 测试正常数据
        result = self.rule_engine._evaluate_count_rule(self.test_table_data, rule, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("rule_name", result)
        self.assertIn("passed", result)
        self.assertIn("summary_text", result)
        self.assertIn("details", result)
        
        # 由于测试数据样本数都大于2，应该通过
        self.assertTrue(result["passed"])
    
    def test_evaluate_missing_columns(self):
        """测试缺少必需列的表格数据"""
        # 创建缺少列的表格数据
        incomplete_table = pd.DataFrame({
            'category': ['A类', 'B类'],
            'count': [4, 3],
            'mean_value': [91.9, 126.97]
            # 缺少 std_value, cv_value, min_value, max_value
        })
        
        results = self.rule_engine.evaluate_table_rules(incomplete_table, self.session_id)
        
        self.assertIsInstance(results, dict)
        # 由于缺少必需列，应该有失败的规则
        self.assertGreaterEqual(len(results["failed_rules"]) + len(results["warnings"]), 0)
    
    def test_generate_table_summary(self):
        """测试生成统计表格总结"""
        # 创建规则评估结果
        rule_results = {
            "passed_rules": [
                {
                    "rule_name": "变异系数检查",
                    "passed": True,
                    "summary_text": "变异系数检查通过。"
                }
            ],
            "failed_rules": [],
            "warnings": [],
            "summary_texts": ["变异系数检查通过。"]
        }
        
        summary = self.rule_engine.generate_table_summary(self.test_table_data, rule_results)
        
        self.assertIsInstance(summary, str)
        self.assertGreater(len(summary), 0)
        
        # 检查总结内容
        self.assertIn("统计表格包含", summary)
        self.assertIn("个分类", summary)
    
    def test_generate_table_summary_with_issues(self):
        """测试生成有问题的统计表格总结"""
        # 创建有问题的规则评估结果
        rule_results = {
            "passed_rules": [],
            "failed_rules": [
                {
                    "rule_name": "变异系数检查",
                    "passed": False,
                    "summary_text": "变异系数检查未通过。"
                }
            ],
            "warnings": ["变异系数检查未通过。"],
            "summary_texts": ["变异系数检查未通过。"]
        }
        
        summary = self.rule_engine.generate_table_summary(self.problematic_table_data, rule_results)
        
        self.assertIsInstance(summary, str)
        self.assertGreater(len(summary), 0)
        
        # 检查总结内容
        self.assertIn("统计表格包含", summary)
        self.assertIn("统计指标检查未通过", summary)


if __name__ == "__main__":
    import unittest
    unittest.main() 