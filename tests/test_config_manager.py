"""
配置管理模块测试
"""

import os
import tempfile
import shutil
import json
import time
from unittest import TestCase
from modules.config_manager import ConfigManager, AppConfig


class TestConfigManager(TestCase):
    """测试配置管理器"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, "test_config.json")
        
        # 创建测试配置文件
        test_config = {
            "data_processing": {
                "missing_value_threshold": 0.1,
                "outlier_threshold": 3.0,
                "data_quality_rules": [
                    {
                        "name": "数据完整性检查",
                        "description": "检查缺失值比例是否超过阈值",
                        "threshold": 0.1,
                        "action": "warn"
                    }
                ]
            },
            "statistical_analysis": {
                "cv_threshold": 0.3,
                "mean_threshold": 100,
                "table_rules": [
                    {
                        "name": "变异系数检查",
                        "description": "检查变异系数是否超过阈值",
                        "threshold": 0.3,
                        "action": "warn"
                    }
                ]
            },
            "llm_prompts": {
                "summary_template": "测试模板",
                "context_background": "测试背景"
            },
            "output_formats": {
                "summary_sections": ["数据质量评估", "统计特征分析"]
            }
        }
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(test_config, f, ensure_ascii=False, indent=2)
        
        self.config_manager = ConfigManager(self.config_path)
    
    def tearDown(self):
        """测试后清理"""
        if self.config_manager:
            self.config_manager.stop_file_watcher()
        shutil.rmtree(self.temp_dir)
    
    def test_config_loading(self):
        """测试配置加载"""
        config = self.config_manager.get_config()
        
        self.assertIsNotNone(config)
        self.assertEqual(config.data_processing.missing_value_threshold, 0.1)
        self.assertEqual(config.data_processing.outlier_threshold, 3.0)
        self.assertEqual(config.statistical_analysis.cv_threshold, 0.3)
        self.assertEqual(config.statistical_analysis.mean_threshold, 100)
        self.assertEqual(config.llm_prompts.summary_template, "测试模板")
        self.assertEqual(config.llm_prompts.context_background, "测试背景")
    
    def test_get_data_processing_config(self):
        """测试获取数据处理配置"""
        dp_config = self.config_manager.get_data_processing_config()
        
        self.assertIsNotNone(dp_config)
        self.assertEqual(dp_config.missing_value_threshold, 0.1)
        self.assertEqual(dp_config.outlier_threshold, 3.0)
        self.assertEqual(len(dp_config.data_quality_rules), 1)
        self.assertEqual(dp_config.data_quality_rules[0].name, "数据完整性检查")
    
    def test_get_statistical_analysis_config(self):
        """测试获取统计分析配置"""
        sa_config = self.config_manager.get_statistical_analysis_config()
        
        self.assertIsNotNone(sa_config)
        self.assertEqual(sa_config.cv_threshold, 0.3)
        self.assertEqual(sa_config.mean_threshold, 100)
        self.assertEqual(len(sa_config.table_rules), 1)
        self.assertEqual(sa_config.table_rules[0].name, "变异系数检查")
    
    def test_get_llm_prompts_config(self):
        """测试获取LLM提示配置"""
        llm_config = self.config_manager.get_llm_prompts_config()
        
        self.assertIsNotNone(llm_config)
        self.assertEqual(llm_config.summary_template, "测试模板")
        self.assertEqual(llm_config.context_background, "测试背景")
    
    def test_get_output_formats_config(self):
        """测试获取输出格式配置"""
        of_config = self.config_manager.get_output_formats_config()
        
        self.assertIsNotNone(of_config)
        self.assertEqual(len(of_config.summary_sections), 2)
        self.assertIn("数据质量评估", of_config.summary_sections)
        self.assertIn("统计特征分析", of_config.summary_sections)
    
    def test_config_validation(self):
        """测试配置验证"""
        is_valid = self.config_manager.validate_config()
        self.assertTrue(is_valid)
    
    def test_get_config_snapshot(self):
        """测试获取配置快照"""
        snapshot = self.config_manager.get_config_snapshot()
        
        self.assertIsInstance(snapshot, dict)
        self.assertIn("data_processing", snapshot)
        self.assertIn("statistical_analysis", snapshot)
        self.assertIn("llm_prompts", snapshot)
        self.assertIn("output_formats", snapshot)
    
    def test_reload_config(self):
        """测试重新加载配置"""
        # 停止文件监控器以避免干扰
        self.config_manager.stop_file_watcher()
        
        # 修改配置文件
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        config_data["data_processing"]["missing_value_threshold"] = 0.2
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, ensure_ascii=False, indent=2)
        
        # 重新加载配置
        success = self.config_manager.reload_config()
        self.assertTrue(success)
        
        # 验证配置已更新
        config = self.config_manager.get_config()
        self.assertEqual(config.data_processing.missing_value_threshold, 0.2)


if __name__ == "__main__":
    import unittest
    unittest.main() 