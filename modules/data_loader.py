"""
数据加载与校验模块
支持多种文件格式的加载和基础校验功能
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Tuple, List
from pathlib import Path
from modules.logger import log_manager
from modules.config_manager import config_manager


class DataValidationError(Exception):
    """数据验证错误"""
    pass


class DataLoader:
    """数据加载器"""
    
    def __init__(self):
        """初始化数据加载器"""
        self.logger = log_manager.get_logger("DataLoader")
    
    def load_file(self, file_path: str) -> pd.DataFrame:
        """
        加载文件为DataFrame
        
        Args:
            file_path: 文件路径
            
        Returns:
            DataFrame对象
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            # 根据文件扩展名选择加载方法
            if file_path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path, encoding='utf-8')
            elif file_path.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            elif file_path.suffix.lower() == '.json':
                df = pd.read_json(file_path)
            else:
                raise ValueError(f"不支持的文件格式: {file_path.suffix}")
            
            self.logger.info(f"文件加载成功: {file_path}, 形状: {df.shape}")
            return df
            
        except Exception as e:
            self.logger.error(f"文件加载失败: {file_path}, 错误: {str(e)}")
            raise
    
    def validate_raw_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        验证原始数据
        
        Args:
            df: 原始数据DataFrame
            
        Returns:
            验证结果字典
        """
        try:
            validation_results = {
                "is_valid": True,
                "issues": [],
                "statistics": {}
            }
            
            # 基础统计信息
            validation_results["statistics"] = {
                "rows": len(df),
                "columns": len(df.columns),
                "missing_values": df.isnull().sum().to_dict(),
                "missing_ratio": (df.isnull().sum() / len(df)).to_dict(),
                "data_types": {col: str(dtype) for col, dtype in df.dtypes.to_dict().items()}
            }
            
            # 获取配置
            config = config_manager.get_data_processing_config()
            if not config:
                self.logger.warning("无法获取数据处理配置，使用默认值")
                missing_threshold = 0.1
                outlier_threshold = 3.0
            else:
                missing_threshold = config.missing_value_threshold
                outlier_threshold = config.outlier_threshold
            
            # 检查缺失值
            for col, ratio in validation_results["statistics"]["missing_ratio"].items():
                if float(ratio) > missing_threshold:
                    issue = f"列 '{col}' 缺失值比例 ({float(ratio):.2%}) 超过阈值 ({missing_threshold:.2%})"
                    validation_results["issues"].append(issue)
                    validation_results["is_valid"] = False
            
            # 检查数值列的异常值
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if col in df.columns:
                    z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                    outliers = z_scores > outlier_threshold
                    outlier_count = outliers.sum()
                    
                    if outlier_count > 0:
                        issue = f"列 '{col}' 发现 {outlier_count} 个异常值 (Z-score > {outlier_threshold})"
                        validation_results["issues"].append(issue)
                        validation_results["is_valid"] = False
            
            # 检查重复行
            duplicate_count = df.duplicated().sum()
            if duplicate_count > 0:
                issue = f"发现 {duplicate_count} 行重复数据"
                validation_results["issues"].append(issue)
                validation_results["is_valid"] = False
            
            self.logger.info(f"数据验证完成，有效: {validation_results['is_valid']}, 问题数: {len(validation_results['issues'])}")
            return validation_results
            
        except Exception as e:
            self.logger.error(f"数据验证失败: {str(e)}")
            raise DataValidationError(f"数据验证失败: {str(e)}")
    
    def validate_table_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        验证统计表格数据
        
        Args:
            df: 统计表格DataFrame
            
        Returns:
            验证结果字典
        """
        try:
            validation_results = {
                "is_valid": True,
                "issues": [],
                "statistics": {}
            }
            
            # 基础统计信息
            validation_results["statistics"] = {
                "rows": len(df),
                "columns": len(df.columns),
                "missing_values": df.isnull().sum().to_dict(),
                "data_types": {col: str(dtype) for col, dtype in df.dtypes.to_dict().items()}
            }
            
            # 检查必需的统计列
            expected_stats_cols = ['count', 'mean_value', 'std_value', 'cv_value', 'min_value', 'max_value']
            missing_stats_cols = [col for col in expected_stats_cols if col not in df.columns]
            
            if missing_stats_cols:
                issue = f"缺少必需的统计列: {missing_stats_cols}"
                validation_results["issues"].append(issue)
                validation_results["is_valid"] = False
            
            # 检查数值列的有效性
            numeric_cols = ['count', 'mean_value', 'std_value', 'cv_value', 'min_value', 'max_value']
            for col in numeric_cols:
                if col in df.columns:
                    # 检查是否为数值类型
                    if not pd.api.types.is_numeric_dtype(df[col]):
                        issue = f"列 '{col}' 不是数值类型"
                        validation_results["issues"].append(issue)
                        validation_results["is_valid"] = False
                        continue
                    
                    # 检查负值
                    if col in ['count', 'std_value', 'cv_value'] and (df[col] < 0).any():
                        issue = f"列 '{col}' 包含负值"
                        validation_results["issues"].append(issue)
                        validation_results["is_valid"] = False
                    
                    # 检查逻辑一致性
                    if all(col in df.columns for col in ['min_value', 'max_value', 'mean_value']):
                        invalid_rows = (df['min_value'] > df['max_value']) | (df['mean_value'] < df['min_value']) | (df['mean_value'] > df['max_value'])
                        if invalid_rows.any():
                            issue = f"发现 {invalid_rows.sum()} 行数据逻辑不一致 (最小值 > 最大值 或 均值不在范围内)"
                            validation_results["issues"].append(issue)
                            validation_results["is_valid"] = False
            
            self.logger.info(f"表格数据验证完成，有效: {validation_results['is_valid']}, 问题数: {len(validation_results['issues'])}")
            return validation_results
            
        except Exception as e:
            self.logger.error(f"表格数据验证失败: {str(e)}")
            raise DataValidationError(f"表格数据验证失败: {str(e)}")
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            # 获取文件基本信息
            stat = file_path.stat()
            file_info = {
                "file_name": file_path.name,
                "file_path": str(file_path),
                "file_size": stat.st_size,
                "file_extension": file_path.suffix.lower(),
                "last_modified": pd.Timestamp(stat.st_mtime, unit='s').isoformat()
            }
            
            # 尝试加载并获取数据信息
            try:
                df = self.load_file(str(file_path))
                file_info.update({
                    "rows": len(df),
                    "columns": len(df.columns),
                    "column_names": list(df.columns),
                    "data_types": df.dtypes.to_dict()
                })
            except Exception as e:
                file_info["load_error"] = str(e)
            
            return file_info
            
        except Exception as e:
            self.logger.error(f"获取文件信息失败: {file_path}, 错误: {str(e)}")
            raise
    
    def load_and_validate_files(self, raw_data_path: str, table_data_path: str) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
        """
        加载并验证原始数据和表格数据
        
        Args:
            raw_data_path: 原始数据文件路径
            table_data_path: 表格数据文件路径
            
        Returns:
            (原始数据DataFrame, 表格数据DataFrame, 验证结果字典)
        """
        try:
            # 加载文件
            raw_df = self.load_file(raw_data_path)
            table_df = self.load_file(table_data_path)
            
            # 验证数据
            raw_validation = self.validate_raw_data(raw_df)
            table_validation = self.validate_table_data(table_df)
            
            # 合并验证结果
            validation_results = {
                "raw_data": raw_validation,
                "table_data": table_validation,
                "overall_valid": raw_validation["is_valid"] and table_validation["is_valid"]
            }
            
            self.logger.info(f"文件加载和验证完成，整体有效: {validation_results['overall_valid']}")
            return raw_df, table_df, validation_results
            
        except Exception as e:
            self.logger.error(f"文件加载和验证失败: {str(e)}")
            raise


# 全局数据加载器实例
data_loader = DataLoader() 