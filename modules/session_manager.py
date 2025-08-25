"""
会话与状态管理模块
提供会话的创建、存储、检索和状态管理功能
"""

import os
import json
import sqlite3
import uuid
import numpy as np
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from modules.logger import log_manager


def safe_json_serialize(obj):
    """安全的JSON序列化函数，处理numpy类型"""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.bool_):
        return bool(obj)
    else:
        return obj


@dataclass
class SessionData:
    """会话数据结构"""
    session_id: str
    timestamp: str
    input_files: Dict[str, Any]
    config_snapshot: Dict[str, Any]
    intermediate_results: Dict[str, Any]
    final_results: Dict[str, Any]
    status: str  # 'running', 'completed', 'failed'
    error_message: Optional[str] = None


class SessionManager:
    """会话管理器"""
    
    def __init__(self, db_path: str = "sessions.db"):
        """
        初始化会话管理器
        
        Args:
            db_path: SQLite数据库路径
        """
        self.db_path = db_path
        self.logger = log_manager.get_logger("SessionManager")
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS sessions (
                        session_id TEXT PRIMARY KEY,
                        timestamp TEXT NOT NULL,
                        input_files TEXT NOT NULL,
                        config_snapshot TEXT NOT NULL,
                        intermediate_results TEXT,
                        final_results TEXT,
                        status TEXT NOT NULL,
                        error_message TEXT
                    )
                ''')
                conn.commit()
                self.logger.info("数据库初始化成功")
        except Exception as e:
            self.logger.error(f"数据库初始化失败: {str(e)}")
            raise
    
    def create_session(self, input_files: Dict[str, Any], config_snapshot: Dict[str, Any]) -> str:
        """
        创建新会话
        
        Args:
            input_files: 输入文件信息
            config_snapshot: 配置快照
            
        Returns:
            会话ID
        """
        session_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        session_data = SessionData(
            session_id=session_id,
            timestamp=timestamp,
            input_files=input_files,
            config_snapshot=config_snapshot,
            intermediate_results={},
            final_results={},
            status="running"
        )
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO sessions 
                    (session_id, timestamp, input_files, config_snapshot, 
                     intermediate_results, final_results, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    session_id,
                    timestamp,
                    json.dumps(input_files, default=safe_json_serialize),
                    json.dumps(config_snapshot, default=safe_json_serialize),
                    json.dumps({}, default=safe_json_serialize),
                    json.dumps({}, default=safe_json_serialize),
                    "running"
                ))
                conn.commit()
                
                self.logger.info(f"会话创建成功: {session_id}")
                log_manager.log_session_start(session_id, input_files)
                
                return session_id
        except Exception as e:
            self.logger.error(f"会话创建失败: {str(e)}")
            raise
    
    def get_session(self, session_id: str) -> Optional[SessionData]:
        """
        获取会话数据
        
        Args:
            session_id: 会话ID
            
        Returns:
            会话数据，如果不存在返回None
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT session_id, timestamp, input_files, config_snapshot,
                           intermediate_results, final_results, status, error_message
                    FROM sessions WHERE session_id = ?
                ''', (session_id,))
                
                row = cursor.fetchone()
                if row:
                    return SessionData(
                        session_id=row[0],
                        timestamp=row[1],
                        input_files=json.loads(row[2]),
                        config_snapshot=json.loads(row[3]),
                        intermediate_results=json.loads(row[4]) if row[4] else {},
                        final_results=json.loads(row[5]) if row[5] else {},
                        status=row[6],
                        error_message=row[7]
                    )
                return None
        except Exception as e:
            self.logger.error(f"获取会话失败: {str(e)}")
            return None
    
    def update_intermediate_results(self, session_id: str, results: Dict[str, Any]):
        """
        更新中间结果
        
        Args:
            session_id: 会话ID
            results: 中间结果
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE sessions 
                    SET intermediate_results = ?
                    WHERE session_id = ?
                ''', (json.dumps(results, default=safe_json_serialize), session_id))
                conn.commit()
                
                self.logger.info(f"中间结果更新成功: {session_id}")
        except Exception as e:
            self.logger.error(f"中间结果更新失败: {str(e)}")
            raise
    
    def update_final_results(self, session_id: str, results: Dict[str, Any]):
        """
        更新最终结果
        
        Args:
            session_id: 会话ID
            results: 最终结果
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE sessions 
                    SET final_results = ?, status = ?
                    WHERE session_id = ?
                ''', (json.dumps(results, default=safe_json_serialize), "completed", session_id))
                conn.commit()
                
                self.logger.info(f"最终结果更新成功: {session_id}")
                log_manager.log_session_end(session_id, results)
        except Exception as e:
            self.logger.error(f"最终结果更新失败: {str(e)}")
            raise
    
    def mark_session_failed(self, session_id: str, error_message: str):
        """
        标记会话为失败状态
        
        Args:
            session_id: 会话ID
            error_message: 错误信息
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE sessions 
                    SET status = ?, error_message = ?
                    WHERE session_id = ?
                ''', ("failed", error_message, session_id))
                conn.commit()
                
                self.logger.error(f"会话标记为失败: {session_id}, 错误: {error_message}")
                log_manager.log_error(session_id, Exception(error_message))
        except Exception as e:
            self.logger.error(f"标记会话失败状态时出错: {str(e)}")
            raise
    
    def list_sessions(self, limit: int = 50) -> List[SessionData]:
        """
        列出最近的会话
        
        Args:
            limit: 返回的会话数量限制
            
        Returns:
            会话列表
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT session_id, timestamp, input_files, config_snapshot,
                           intermediate_results, final_results, status, error_message
                    FROM sessions 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (limit,))
                
                sessions = []
                for row in cursor.fetchall():
                    sessions.append(SessionData(
                        session_id=row[0],
                        timestamp=row[1],
                        input_files=json.loads(row[2]),
                        config_snapshot=json.loads(row[3]),
                        intermediate_results=json.loads(row[4]) if row[4] else {},
                        final_results=json.loads(row[5]) if row[5] else {},
                        status=row[6],
                        error_message=row[7]
                    ))
                
                return sessions
        except Exception as e:
            self.logger.error(f"列出会话失败: {str(e)}")
            return []
    
    def delete_session(self, session_id: str) -> bool:
        """
        删除会话
        
        Args:
            session_id: 会话ID
            
        Returns:
            是否删除成功
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM sessions WHERE session_id = ?', (session_id,))
                conn.commit()
                
                if cursor.rowcount > 0:
                    self.logger.info(f"会话删除成功: {session_id}")
                    return True
                else:
                    self.logger.warning(f"会话不存在: {session_id}")
                    return False
        except Exception as e:
            self.logger.error(f"删除会话失败: {str(e)}")
            return False


# 全局会话管理器实例
session_manager = SessionManager() 