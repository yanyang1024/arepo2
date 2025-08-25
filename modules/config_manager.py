"""
配置管理模块
支持配置的加载、验证和热重载功能
"""

import os
import json
import time
from typing import Dict, Any, Optional
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pydantic import BaseModel, Field
from modules.logger import log_manager


class DataQualityRule(BaseModel):
    """数据质量规则"""
    name: str
    description: str
    threshold: float
    action: str = "warn"  # warn, error, ignore


class TableRule(BaseModel):
    """表格分析规则"""
    name: str
    description: str
    threshold: Optional[float] = None
    min_threshold: Optional[float] = None
    max_threshold: Optional[float] = None
    action: str = "warn"


class DataProcessingConfig(BaseModel):
    """数据处理配置"""
    missing_value_threshold: float = 0.1
    outlier_threshold: float = 3.0
    data_quality_rules: list[DataQualityRule] = Field(default_factory=list)


class StatisticalAnalysisConfig(BaseModel):
    """统计分析配置"""
    cv_threshold: float = 0.3
    mean_threshold: float = 100
    table_rules: list[TableRule] = Field(default_factory=list)


class LLMPromptsConfig(BaseModel):
    """LLM提示配置"""
    summary_template: str
    context_background: str


class OutputFormatsConfig(BaseModel):
    """输出格式配置"""
    summary_sections: list[str] = Field(default_factory=list)


class AppConfig(BaseModel):
    """应用配置"""
    data_processing: DataProcessingConfig
    statistical_analysis: StatisticalAnalysisConfig
    llm_prompts: LLMPromptsConfig
    output_formats: OutputFormatsConfig


class ConfigFileHandler(FileSystemEventHandler):
    """配置文件变化处理器"""
    
    def __init__(self, config_manager):
        self.config_manager = config_manager
    
    def on_modified(self, event):
        if not event.is_directory and event.src_path.endswith('.json'):
            self.config_manager.reload_config()


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: str = "config/config.json"):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = Path(config_path)
        self.logger = log_manager.get_logger("ConfigManager")
        self.config: Optional[AppConfig] = None
        self.last_modified = 0
        self.observer = None
        
        # 加载初始配置
        self.load_config()
        
        # 启动文件监控
        self.start_file_watcher()
    
    def load_config(self) -> bool:
        """
        加载配置文件
        
        Returns:
            是否加载成功
        """
        try:
            if not self.config_path.exists():
                self.logger.error(f"配置文件不存在: {self.config_path}")
                return False
            
            # 检查文件是否被修改
            current_mtime = self.config_path.stat().st_mtime
            if current_mtime <= self.last_modified:
                return True  # 文件未修改，无需重新加载
            
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # 验证配置
            self.config = AppConfig(**config_data)
            self.last_modified = current_mtime
            
            self.logger.info(f"配置加载成功: {self.config_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"配置加载失败: {str(e)}")
            return False
    
    def reload_config(self) -> bool:
        """
        重新加载配置
        
        Returns:
            是否重新加载成功
        """
        self.logger.info("检测到配置文件变化，重新加载配置")
        return self.load_config()
    
    def get_config(self) -> Optional[AppConfig]:
        """
        获取当前配置
        
        Returns:
            当前配置对象
        """
        if self.config is None:
            self.load_config()
        return self.config
    
    def get_data_processing_config(self) -> Optional[DataProcessingConfig]:
        """获取数据处理配置"""
        config = self.get_config()
        return config.data_processing if config else None
    
    def get_statistical_analysis_config(self) -> Optional[StatisticalAnalysisConfig]:
        """获取统计分析配置"""
        config = self.get_config()
        return config.statistical_analysis if config else None
    
    def get_llm_prompts_config(self) -> Optional[LLMPromptsConfig]:
        """获取LLM提示配置"""
        config = self.get_config()
        return config.llm_prompts if config else None
    
    def get_output_formats_config(self) -> Optional[OutputFormatsConfig]:
        """获取输出格式配置"""
        config = self.get_config()
        return config.output_formats if config else None
    
    def start_file_watcher(self):
        """启动文件监控"""
        try:
            self.observer = Observer()
            event_handler = ConfigFileHandler(self)
            self.observer.schedule(event_handler, str(self.config_path.parent), recursive=False)
            self.observer.start()
            self.logger.info("配置文件监控已启动")
        except Exception as e:
            self.logger.error(f"启动文件监控失败: {str(e)}")
    
    def stop_file_watcher(self):
        """停止文件监控"""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.logger.info("配置文件监控已停止")
    
    def validate_config(self) -> bool:
        """
        验证配置有效性
        
        Returns:
            配置是否有效
        """
        try:
            config = self.get_config()
            if config is None:
                return False
            
            # 验证数据处理配置
            dp_config = config.data_processing
            if dp_config.missing_value_threshold < 0 or dp_config.missing_value_threshold > 1:
                self.logger.error("缺失值阈值必须在0-1之间")
                return False
            
            if dp_config.outlier_threshold <= 0:
                self.logger.error("异常值阈值必须大于0")
                return False
            
            # 验证统计分析配置
            sa_config = config.statistical_analysis
            if sa_config.cv_threshold <= 0:
                self.logger.error("变异系数阈值必须大于0")
                return False
            
            if sa_config.mean_threshold <= 0:
                self.logger.error("均值阈值必须大于0")
                return False
            
            self.logger.info("配置验证通过")
            return True
            
        except Exception as e:
            self.logger.error(f"配置验证失败: {str(e)}")
            return False
    
    def get_config_snapshot(self) -> Dict[str, Any]:
        """
        获取配置快照
        
        Returns:
            配置快照字典
        """
        config = self.get_config()
        if config:
            return config.model_dump()
        return {}


# 全局配置管理器实例
config_manager = ConfigManager() 