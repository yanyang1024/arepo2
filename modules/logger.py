"""
日志与调试模块
提供结构化的日志记录功能，支持不同级别的日志输出
"""

import os
import sys
from datetime import datetime
from typing import Optional, Dict, Any
from loguru import logger


class LoggerManager:
    """日志管理器"""
    
    def __init__(self, log_dir: str = "logs", log_level: str = "INFO"):
        """
        初始化日志管理器
        
        Args:
            log_dir: 日志文件目录
            log_level: 日志级别
        """
        self.log_dir = log_dir
        self.log_level = log_level
        self._setup_logger()
    
    def _setup_logger(self):
        """设置日志配置"""
        # 确保日志目录存在
        os.makedirs(self.log_dir, exist_ok=True)
        
        # 移除默认的日志处理器
        logger.remove()
        
        # 添加控制台输出
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=self.log_level,
            colorize=True
        )
        
        # 添加文件输出
        log_file = os.path.join(self.log_dir, f"app_{datetime.now().strftime('%Y%m%d')}.log")
        logger.add(
            log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=self.log_level,
            rotation="1 day",
            retention="30 days",
            compression="zip"
        )
    
    def get_logger(self, name: str = __name__):
        """
        获取logger实例
        
        Args:
            name: logger名称
            
        Returns:
            logger实例
        """
        return logger.bind(name=name)
    
    def log_session_start(self, session_id: str, data: Dict[str, Any]):
        """记录会话开始"""
        logger.info(f"会话开始 - Session ID: {session_id}", extra={"session_id": session_id, "data": data})
    
    def log_session_end(self, session_id: str, result: Dict[str, Any]):
        """记录会话结束"""
        logger.info(f"会话结束 - Session ID: {session_id}", extra={"session_id": session_id, "result": result})
    
    def log_data_processing(self, session_id: str, step: str, data: Dict[str, Any]):
        """记录数据处理步骤"""
        logger.info(f"数据处理 - {step}", extra={"session_id": session_id, "step": step, "data": data})
    
    def log_rule_evaluation(self, session_id: str, rule_name: str, result: Dict[str, Any]):
        """记录规则评估结果"""
        logger.info(f"规则评估 - {rule_name}", extra={"session_id": session_id, "rule_name": rule_name, "result": result})
    
    def log_error(self, session_id: str, error: Exception, context: Dict[str, Any] = None):
        """记录错误信息"""
        logger.error(f"错误发生 - {str(error)}", extra={"session_id": session_id, "error": str(error), "context": context})


# 全局日志管理器实例
log_manager = LoggerManager() 