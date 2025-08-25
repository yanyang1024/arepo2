"""
原始数据固定规则引擎
根据配置对原始数据进行规则判断，生成固定文段
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from modules.logger import log_manager
from modules.config_manager import config_manager


class RawDataRuleEngine:
    """原始数据规则引擎"""
    
    def __init__(self):
        """初始化规则引擎"""
        self.logger = log_manager.get_logger("RawDataRuleEngine")
    
    def evaluate_data_quality_rules(self, df: pd.DataFrame, session_id: str) -> Dict[str, Any]:
        """
        评估数据质量规则
        
        Args:
            df: 原始数据DataFrame
            session_id: 会话ID
            
        Returns:
            规则评估结果
        """
        try:
            results = {
                "passed_rules": [],
                "failed_rules": [],
                "warnings": [],
                "summary_texts": []
            }
            
            # 获取配置
            config = config_manager.get_data_processing_config()
            if not config:
                self.logger.warning("无法获取数据处理配置，使用默认规则")
                return self._evaluate_default_rules(df, session_id)
            
            # 评估每个规则
            for rule in config.data_quality_rules:
                rule_result = self._evaluate_single_rule(df, rule, session_id)
                
                if rule_result["passed"]:
                    results["passed_rules"].append(rule_result)
                    results["summary_texts"].append(rule_result["summary_text"])
                else:
                    results["failed_rules"].append(rule_result)
                    if rule.action == "warn":
                        results["warnings"].append(rule_result["summary_text"])
                    else:
                        results["summary_texts"].append(rule_result["summary_text"])
            
            # 记录评估结果
            log_manager.log_rule_evaluation(session_id, "原始数据质量规则", results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"数据质量规则评估失败: {str(e)}")
            raise
    
    def _evaluate_single_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """
        评估单个规则
        
        Args:
            df: 原始数据DataFrame
            rule: 规则对象
            session_id: 会话ID
            
        Returns:
            单个规则评估结果
        """
        try:
            rule_name = rule.name
            threshold = rule.threshold
            
            if "数据完整性" in rule_name:
                return self._evaluate_completeness_rule(df, rule, session_id)
            elif "异常值" in rule_name:
                return self._evaluate_outlier_rule(df, rule, session_id)
            elif "重复数据" in rule_name:
                return self._evaluate_duplicate_rule(df, rule, session_id)
            else:
                # 默认规则评估
                return self._evaluate_generic_rule(df, rule, session_id)
                
        except Exception as e:
            self.logger.error(f"规则评估失败: {rule_name}, 错误: {str(e)}")
            return {
                "rule_name": rule_name,
                "passed": False,
                "summary_text": f"规则 '{rule_name}' 评估失败: {str(e)}",
                "details": {"error": str(e)}
            }
    
    def _evaluate_completeness_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估数据完整性规则"""
        missing_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
        passed = missing_ratio <= rule.threshold
        
        summary_text = (
            f"数据完整性检查{'通过' if passed else '未通过'}。"
            f"缺失值比例为 {missing_ratio:.2%}，"
            f"{'低于' if passed else '超过'}阈值 {rule.threshold:.2%}。"
        )
        
        return {
            "rule_name": rule.name,
            "passed": passed,
            "summary_text": summary_text,
            "details": {
                "missing_ratio": missing_ratio,
                "threshold": rule.threshold,
                "total_cells": len(df) * len(df.columns),
                "missing_cells": df.isnull().sum().sum()
            }
        }
    
    def _evaluate_outlier_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估异常值规则"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        outlier_counts = {}
        total_outliers = 0
        
        for col in numeric_cols:
            if col in df.columns:
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                outliers = z_scores > rule.threshold
                outlier_count = outliers.sum()
                outlier_counts[col] = outlier_count
                total_outliers += outlier_count
        
        # 简单判断：如果异常值总数超过数据行数的10%，则认为未通过
        outlier_ratio = total_outliers / len(df) if len(df) > 0 else 0
        passed = outlier_ratio <= 0.1
        
        summary_text = (
            f"异常值检查{'通过' if passed else '未通过'}。"
            f"发现 {total_outliers} 个异常值，"
            f"异常值比例为 {outlier_ratio:.2%}。"
        )
        
        return {
            "rule_name": rule.name,
            "passed": passed,
            "summary_text": summary_text,
            "details": {
                "outlier_counts": outlier_counts,
                "total_outliers": total_outliers,
                "outlier_ratio": outlier_ratio,
                "threshold": rule.threshold
            }
        }
    
    def _evaluate_duplicate_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估重复数据规则"""
        duplicate_count = df.duplicated().sum()
        duplicate_ratio = duplicate_count / len(df) if len(df) > 0 else 0
        passed = duplicate_ratio <= rule.threshold
        
        summary_text = (
            f"重复数据检查{'通过' if passed else '未通过'}。"
            f"发现 {duplicate_count} 行重复数据，"
            f"重复比例为 {duplicate_ratio:.2%}。"
        )
        
        return {
            "rule_name": rule.name,
            "passed": passed,
            "summary_text": summary_text,
            "details": {
                "duplicate_count": duplicate_count,
                "duplicate_ratio": duplicate_ratio,
                "threshold": rule.threshold
            }
        }
    
    def _evaluate_generic_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估通用规则"""
        # 默认通过，具体实现可以根据需要扩展
        return {
            "rule_name": rule.name,
            "passed": True,
            "summary_text": f"规则 '{rule.name}' 评估通过。",
            "details": {"message": "通用规则评估"}
        }
    
    def _evaluate_default_rules(self, df: pd.DataFrame, session_id: str) -> Dict[str, Any]:
        """
        评估默认规则（当配置不可用时）
        
        Args:
            df: 原始数据DataFrame
            session_id: 会话ID
            
        Returns:
            默认规则评估结果
        """
        results = {
            "passed_rules": [],
            "failed_rules": [],
            "warnings": [],
            "summary_texts": []
        }
        
        # 默认数据完整性检查
        missing_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
        completeness_passed = missing_ratio <= 0.1
        
        completeness_result = {
            "rule_name": "数据完整性检查",
            "passed": completeness_passed,
            "summary_text": (
                f"数据完整性检查{'通过' if completeness_passed else '未通过'}。"
                f"缺失值比例为 {missing_ratio:.2%}。"
            ),
            "details": {"missing_ratio": missing_ratio}
        }
        
        if completeness_passed:
            results["passed_rules"].append(completeness_result)
            results["summary_texts"].append(completeness_result["summary_text"])
        else:
            results["failed_rules"].append(completeness_result)
            results["warnings"].append(completeness_result["summary_text"])
        
        # 默认异常值检查
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        total_outliers = 0
        
        for col in numeric_cols:
            if col in df.columns:
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                outliers = z_scores > 3.0
                total_outliers += outliers.sum()
        
        outlier_ratio = total_outliers / len(df) if len(df) > 0 else 0
        outlier_passed = outlier_ratio <= 0.1
        
        outlier_result = {
            "rule_name": "异常值检查",
            "passed": outlier_passed,
            "summary_text": (
                f"异常值检查{'通过' if outlier_passed else '未通过'}。"
                f"发现 {total_outliers} 个异常值。"
            ),
            "details": {"total_outliers": total_outliers, "outlier_ratio": outlier_ratio}
        }
        
        if outlier_passed:
            results["passed_rules"].append(outlier_result)
            results["summary_texts"].append(outlier_result["summary_text"])
        else:
            results["failed_rules"].append(outlier_result)
            results["warnings"].append(outlier_result["summary_text"])
        
        return results
    
    def generate_raw_data_summary(self, df: pd.DataFrame, rule_results: Dict[str, Any]) -> str:
        """
        生成原始数据总结文段
        
        Args:
            df: 原始数据DataFrame
            rule_results: 规则评估结果
            
        Returns:
            总结文段
        """
        try:
            # 基础统计信息
            total_rows = len(df)
            total_cols = len(df.columns)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            
            summary_parts = []
            
            # 数据概况
            summary_parts.append(f"原始数据包含 {total_rows} 行 {total_cols} 列数据。")
            
            # 数值列统计
            if len(numeric_cols) > 0:
                numeric_summary = []
                for col in numeric_cols:
                    if col in df.columns:
                        mean_val = df[col].mean()
                        std_val = df[col].std()
                        numeric_summary.append(f"{col}列均值{mean_val:.2f}，标准差{std_val:.2f}")
                
                if numeric_summary:
                    summary_parts.append(f"数值列统计：{', '.join(numeric_summary)}。")
            
            # 规则评估结果
            passed_count = len(rule_results["passed_rules"])
            failed_count = len(rule_results["failed_rules"])
            
            if passed_count > 0 and failed_count == 0:
                summary_parts.append("所有数据质量检查规则均通过，数据质量良好。")
            elif passed_count > 0 and failed_count > 0:
                summary_parts.append(f"数据质量检查：{passed_count}项通过，{failed_count}项未通过。")
            else:
                summary_parts.append("数据质量检查未通过，需要进一步处理。")
            
            # 警告信息
            if rule_results["warnings"]:
                summary_parts.append(f"发现{len(rule_results['warnings'])}个警告：{' '.join(rule_results['warnings'])}")
            
            return " ".join(summary_parts)
            
        except Exception as e:
            self.logger.error(f"生成原始数据总结失败: {str(e)}")
            return f"原始数据分析完成，但在生成总结时出现错误: {str(e)}"


# 全局原始数据规则引擎实例
raw_data_rule_engine = RawDataRuleEngine() 