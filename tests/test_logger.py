"""
日志模块测试
"""

import os
import tempfile
import shutil
from unittest import TestCase
from modules.logger import LoggerManager


class TestLoggerManager(TestCase):
    """测试日志管理器"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.log_manager = LoggerManager(log_dir=self.temp_dir, log_level="DEBUG")
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir)
    
    def test_logger_initialization(self):
        """测试日志管理器初始化"""
        self.assertIsNotNone(self.log_manager)
        self.assertEqual(self.log_manager.log_dir, self.temp_dir)
        self.assertEqual(self.log_manager.log_level, "DEBUG")
        self.assertTrue(os.path.exists(self.temp_dir))
    
    def test_get_logger(self):
        """测试获取logger实例"""
        logger = self.log_manager.get_logger("test_module")
        self.assertIsNotNone(logger)
    
    def test_log_session_start(self):
        """测试会话开始日志"""
        session_id = "test_session_123"
        data = {"file_count": 2, "data_type": "csv"}
        
        # 这里只是测试方法调用不会出错
        self.log_manager.log_session_start(session_id, data)
        self.assertTrue(True)  # 如果执行到这里说明没有异常
    
    def test_log_session_end(self):
        """测试会话结束日志"""
        session_id = "test_session_123"
        result = {"status": "success", "summary_count": 3}
        
        self.log_manager.log_session_end(session_id, result)
        self.assertTrue(True)
    
    def test_log_data_processing(self):
        """测试数据处理日志"""
        session_id = "test_session_123"
        step = "数据加载"
        data = {"rows": 100, "columns": 5}
        
        self.log_manager.log_data_processing(session_id, step, data)
        self.assertTrue(True)
    
    def test_log_rule_evaluation(self):
        """测试规则评估日志"""
        session_id = "test_session_123"
        rule_name = "数据完整性检查"
        result = {"passed": True, "issues": []}
        
        self.log_manager.log_rule_evaluation(session_id, rule_name, result)
        self.assertTrue(True)
    
    def test_log_error(self):
        """测试错误日志"""
        session_id = "test_session_123"
        error = ValueError("测试错误")
        context = {"step": "数据验证", "file": "test.csv"}
        
        self.log_manager.log_error(session_id, error, context)
        self.assertTrue(True)


if __name__ == "__main__":
    import unittest
    unittest.main() 