"""
会话管理模块测试
"""

import os
import tempfile
import shutil
import json
from unittest import TestCase
from modules.session_manager import SessionManager, SessionData


class TestSessionManager(TestCase):
    """测试会话管理器"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_sessions.db")
        self.session_manager = SessionManager(db_path=self.db_path)
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir)
    
    def test_session_creation(self):
        """测试会话创建"""
        input_files = {"raw_data": "data.csv", "table": "table.xlsx"}
        config_snapshot = {"threshold": 0.1, "rules": ["rule1", "rule2"]}
        
        session_id = self.session_manager.create_session(input_files, config_snapshot)
        
        self.assertIsNotNone(session_id)
        self.assertTrue(len(session_id) > 0)
        
        # 验证会话数据
        session = self.session_manager.get_session(session_id)
        self.assertIsNotNone(session)
        self.assertEqual(session.session_id, session_id)
        self.assertEqual(session.input_files, input_files)
        self.assertEqual(session.config_snapshot, config_snapshot)
        self.assertEqual(session.status, "running")
    
    def test_get_nonexistent_session(self):
        """测试获取不存在的会话"""
        session = self.session_manager.get_session("nonexistent_session_id")
        self.assertIsNone(session)
    
    def test_update_intermediate_results(self):
        """测试更新中间结果"""
        # 创建会话
        input_files = {"raw_data": "data.csv"}
        config_snapshot = {"threshold": 0.1}
        session_id = self.session_manager.create_session(input_files, config_snapshot)
        
        # 更新中间结果
        intermediate_results = {"step1": "completed", "step2": "processing"}
        self.session_manager.update_intermediate_results(session_id, intermediate_results)
        
        # 验证更新
        session = self.session_manager.get_session(session_id)
        self.assertEqual(session.intermediate_results, intermediate_results)
    
    def test_update_final_results(self):
        """测试更新最终结果"""
        # 创建会话
        input_files = {"raw_data": "data.csv"}
        config_snapshot = {"threshold": 0.1}
        session_id = self.session_manager.create_session(input_files, config_snapshot)
        
        # 更新最终结果
        final_results = {"summary": "分析完成", "status": "success"}
        self.session_manager.update_final_results(session_id, final_results)
        
        # 验证更新
        session = self.session_manager.get_session(session_id)
        self.assertEqual(session.final_results, final_results)
        self.assertEqual(session.status, "completed")
    
    def test_mark_session_failed(self):
        """测试标记会话失败"""
        # 创建会话
        input_files = {"raw_data": "data.csv"}
        config_snapshot = {"threshold": 0.1}
        session_id = self.session_manager.create_session(input_files, config_snapshot)
        
        # 标记失败
        error_message = "数据处理失败"
        self.session_manager.mark_session_failed(session_id, error_message)
        
        # 验证状态
        session = self.session_manager.get_session(session_id)
        self.assertEqual(session.status, "failed")
        self.assertEqual(session.error_message, error_message)
    
    def test_list_sessions(self):
        """测试列出会话"""
        # 创建多个会话
        for i in range(3):
            input_files = {"raw_data": f"data_{i}.csv"}
            config_snapshot = {"threshold": 0.1 + i * 0.1}
            self.session_manager.create_session(input_files, config_snapshot)
        
        # 列出会话
        sessions = self.session_manager.list_sessions(limit=10)
        
        # 验证结果
        self.assertEqual(len(sessions), 3)
        # 验证按时间倒序排列
        timestamps = [s.timestamp for s in sessions]
        self.assertEqual(timestamps, sorted(timestamps, reverse=True))
    
    def test_delete_session(self):
        """测试删除会话"""
        # 创建会话
        input_files = {"raw_data": "data.csv"}
        config_snapshot = {"threshold": 0.1}
        session_id = self.session_manager.create_session(input_files, config_snapshot)
        
        # 验证会话存在
        session = self.session_manager.get_session(session_id)
        self.assertIsNotNone(session)
        
        # 删除会话
        result = self.session_manager.delete_session(session_id)
        self.assertTrue(result)
        
        # 验证会话已删除
        session = self.session_manager.get_session(session_id)
        self.assertIsNone(session)
    
    def test_delete_nonexistent_session(self):
        """测试删除不存在的会话"""
        result = self.session_manager.delete_session("nonexistent_session_id")
        self.assertFalse(result)


if __name__ == "__main__":
    import unittest
    unittest.main() 