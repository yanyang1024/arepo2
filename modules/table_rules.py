"""
统计表格固定规则引擎
对统计表格进行规则判断，生成固定文段
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from modules.logger import log_manager
from modules.config_manager import config_manager


class TableRuleEngine:
    """统计表格规则引擎"""
    
    def __init__(self):
        """初始化规则引擎"""
        self.logger = log_manager.get_logger("TableRuleEngine")
    
    def evaluate_table_rules(self, df: pd.DataFrame, session_id: str) -> Dict[str, Any]:
        """
        评估统计表格规则
        
        Args:
            df: 统计表格DataFrame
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
            config = config_manager.get_statistical_analysis_config()
            if not config:
                self.logger.warning("无法获取统计分析配置，使用默认规则")
                return self._evaluate_default_table_rules(df, session_id)
            
            # 评估每个规则
            for rule in config.table_rules:
                rule_result = self._evaluate_single_table_rule(df, rule, session_id)
                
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
            log_manager.log_rule_evaluation(session_id, "统计表格规则", results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"统计表格规则评估失败: {str(e)}")
            raise
    
    def _evaluate_single_table_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """
        评估单个表格规则
        
        Args:
            df: 统计表格DataFrame
            rule: 规则对象
            session_id: 会话ID
            
        Returns:
            单个规则评估结果
        """
        try:
            rule_name = rule.name
            
            if "变异系数" in rule_name:
                return self._evaluate_cv_rule(df, rule, session_id)
            elif "均值" in rule_name:
                return self._evaluate_mean_rule(df, rule, session_id)
            elif "标准差" in rule_name:
                return self._evaluate_std_rule(df, rule, session_id)
            elif "样本数" in rule_name:
                return self._evaluate_count_rule(df, rule, session_id)
            else:
                # 默认规则评估
                return self._evaluate_generic_table_rule(df, rule, session_id)
                
        except Exception as e:
            self.logger.error(f"表格规则评估失败: {rule_name}, 错误: {str(e)}")
            return {
                "rule_name": rule_name,
                "passed": False,
                "summary_text": f"规则 '{rule_name}' 评估失败: {str(e)}",
                "details": {"error": str(e)}
            }
    
    def _evaluate_cv_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估变异系数规则"""
        if 'cv_value' not in df.columns:
            return {
                "rule_name": rule.name,
                "passed": False,
                "summary_text": f"规则 '{rule.name}' 评估失败: 缺少cv_value列",
                "details": {"error": "缺少cv_value列"}
            }
        
        # 排除总计行
        data_rows = df[df['category'] != '总计'] if 'category' in df.columns else df
        
        # 检查变异系数是否超过阈值
        high_cv_rows = data_rows[data_rows['cv_value'] > rule.threshold]
        passed = len(high_cv_rows) == 0
        
        summary_text = (
            f"变异系数检查{'通过' if passed else '未通过'}。"
            f"发现 {len(high_cv_rows)} 个类别的变异系数超过阈值 {rule.threshold}。"
        )
        
        return {
            "rule_name": rule.name,
            "passed": passed,
            "summary_text": summary_text,
            "details": {
                "high_cv_categories": high_cv_rows['category'].tolist() if 'category' in high_cv_rows.columns else [],
                "threshold": rule.threshold,
                "max_cv": data_rows['cv_value'].max() if len(data_rows) > 0 else 0
            }
        }
    
    def _evaluate_mean_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估均值规则"""
        if 'mean_value' not in df.columns:
            return {
                "rule_name": rule.name,
                "passed": False,
                "summary_text": f"规则 '{rule.name}' 评估失败: 缺少mean_value列",
                "details": {"error": "缺少mean_value列"}
            }
        
        # 排除总计行
        data_rows = df[df['category'] != '总计'] if 'category' in df.columns else df
        
        # 初始化变量
        out_of_range_rows = pd.DataFrame()
        high_mean_rows = pd.DataFrame()
        
        # 检查均值是否在范围内
        if hasattr(rule, 'min_threshold') and hasattr(rule, 'max_threshold'):
            # 范围检查
            out_of_range_rows = data_rows[
                (data_rows['mean_value'] < rule.min_threshold) | 
                (data_rows['mean_value'] > rule.max_threshold)
            ]
            passed = len(out_of_range_rows) == 0
            
            summary_text = (
                f"均值范围检查{'通过' if passed else '未通过'}。"
                f"发现 {len(out_of_range_rows)} 个类别的均值超出范围 [{rule.min_threshold}, {rule.max_threshold}]。"
            )
        else:
            # 单一阈值检查
            threshold = getattr(rule, 'threshold', 100)
            high_mean_rows = data_rows[data_rows['mean_value'] > threshold]
            passed = len(high_mean_rows) == 0
            
            summary_text = (
                f"均值阈值检查{'通过' if passed else '未通过'}。"
                f"发现 {len(high_mean_rows)} 个类别的均值超过阈值 {threshold}。"
            )
        
        return {
            "rule_name": rule.name,
            "passed": passed,
            "summary_text": summary_text,
            "details": {
                "out_of_range_categories": out_of_range_rows['category'].tolist() if 'category' in out_of_range_rows.columns else [],
                "high_mean_categories": high_mean_rows['category'].tolist() if 'category' in high_mean_rows.columns else [],
                "min_threshold": getattr(rule, 'min_threshold', None),
                "max_threshold": getattr(rule, 'max_threshold', None),
                "threshold": getattr(rule, 'threshold', None)
            }
        }
    
    def _evaluate_std_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估标准差规则"""
        if 'std_value' not in df.columns:
            return {
                "rule_name": rule.name,
                "passed": False,
                "summary_text": f"规则 '{rule.name}' 评估失败: 缺少std_value列",
                "details": {"error": "缺少std_value列"}
            }
        
        # 排除总计行
        data_rows = df[df['category'] != '总计'] if 'category' in df.columns else df
        
        # 检查标准差是否超过阈值
        high_std_rows = data_rows[data_rows['std_value'] > rule.threshold]
        passed = len(high_std_rows) == 0
        
        summary_text = (
            f"标准差检查{'通过' if passed else '未通过'}。"
            f"发现 {len(high_std_rows)} 个类别的标准差超过阈值 {rule.threshold}。"
        )
        
        return {
            "rule_name": rule.name,
            "passed": passed,
            "summary_text": summary_text,
            "details": {
                "high_std_categories": high_std_rows['category'].tolist() if 'category' in high_std_rows.columns else [],
                "threshold": rule.threshold,
                "max_std": data_rows['std_value'].max() if len(data_rows) > 0 else 0
            }
        }
    
    def _evaluate_count_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估样本数规则"""
        if 'count' not in df.columns:
            return {
                "rule_name": rule.name,
                "passed": False,
                "summary_text": f"规则 '{rule.name}' 评估失败: 缺少count列",
                "details": {"error": "缺少count列"}
            }
        
        # 排除总计行
        data_rows = df[df['category'] != '总计'] if 'category' in df.columns else df
        
        # 检查样本数是否满足要求
        low_count_rows = data_rows[data_rows['count'] < rule.threshold]
        passed = len(low_count_rows) == 0
        
        summary_text = (
            f"样本数检查{'通过' if passed else '未通过'}。"
            f"发现 {len(low_count_rows)} 个类别的样本数少于阈值 {rule.threshold}。"
        )
        
        return {
            "rule_name": rule.name,
            "passed": passed,
            "summary_text": summary_text,
            "details": {
                "low_count_categories": low_count_rows['category'].tolist() if 'category' in low_count_rows.columns else [],
                "threshold": rule.threshold,
                "min_count": data_rows['count'].min() if len(data_rows) > 0 else 0
            }
        }
    
    def _evaluate_generic_table_rule(self, df: pd.DataFrame, rule, session_id: str) -> Dict[str, Any]:
        """评估通用表格规则"""
        # 默认通过，具体实现可以根据需要扩展
        return {
            "rule_name": rule.name,
            "passed": True,
            "summary_text": f"规则 '{rule.name}' 评估通过。",
            "details": {"message": "通用表格规则评估"}
        }
    
    def _evaluate_default_table_rules(self, df: pd.DataFrame, session_id: str) -> Dict[str, Any]:
        """
        评估默认表格规则（当配置不可用时）
        
        Args:
            df: 统计表格DataFrame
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
        
        # 检查必需的列
        required_cols = ['count', 'mean_value', 'std_value', 'cv_value', 'min_value', 'max_value']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            missing_cols_result = {
                "rule_name": "必需列检查",
                "passed": False,
                "summary_text": f"缺少必需的统计列: {missing_cols}",
                "details": {"missing_cols": missing_cols}
            }
            results["failed_rules"].append(missing_cols_result)
            results["warnings"].append(missing_cols_result["summary_text"])
        else:
            # 默认变异系数检查
            data_rows = df[df['category'] != '总计'] if 'category' in df.columns else df
            high_cv_rows = data_rows[data_rows['cv_value'] > 0.3]
            cv_passed = len(high_cv_rows) == 0
            
            cv_result = {
                "rule_name": "变异系数检查",
                "passed": cv_passed,
                "summary_text": (
                    f"变异系数检查{'通过' if cv_passed else '未通过'}。"
                    f"发现 {len(high_cv_rows)} 个类别的变异系数超过阈值 0.3。"
                ),
                "details": {"high_cv_count": len(high_cv_rows)}
            }
            
            if cv_passed:
                results["passed_rules"].append(cv_result)
                results["summary_texts"].append(cv_result["summary_text"])
            else:
                results["failed_rules"].append(cv_result)
                results["warnings"].append(cv_result["summary_text"])
            
            # 默认均值检查
            high_mean_rows = data_rows[data_rows['mean_value'] > 200]
            mean_passed = len(high_mean_rows) == 0
            
            mean_result = {
                "rule_name": "均值检查",
                "passed": mean_passed,
                "summary_text": (
                    f"均值检查{'通过' if mean_passed else '未通过'}。"
                    f"发现 {len(high_mean_rows)} 个类别的均值超过阈值 200。"
                ),
                "details": {"high_mean_count": len(high_mean_rows)}
            }
            
            if mean_passed:
                results["passed_rules"].append(mean_result)
                results["summary_texts"].append(mean_result["summary_text"])
            else:
                results["failed_rules"].append(mean_result)
                results["warnings"].append(mean_result["summary_text"])
        
        return results
    
    def generate_table_summary(self, df: pd.DataFrame, rule_results: Dict[str, Any]) -> str:
        """
        生成统计表格总结文段
        
        Args:
            df: 统计表格DataFrame
            rule_results: 规则评估结果
            
        Returns:
            总结文段
        """
        try:
            summary_parts = []
            
            # 基础统计信息
            total_categories = len(df) - 1 if 'category' in df.columns and '总计' in df['category'].values else len(df)
            summary_parts.append(f"统计表格包含 {total_categories} 个分类的统计数据。")
            
            # 统计指标概况
            if 'mean_value' in df.columns and 'cv_value' in df.columns:
                data_rows = df[df['category'] != '总计'] if 'category' in df.columns else df
                if len(data_rows) > 0:
                    avg_mean = data_rows['mean_value'].mean()
                    avg_cv = data_rows['cv_value'].mean()
                    summary_parts.append(f"各分类平均值为 {avg_mean:.2f}，平均变异系数为 {avg_cv:.3f}。")
            
            # 规则评估结果
            passed_count = len(rule_results["passed_rules"])
            failed_count = len(rule_results["failed_rules"])
            
            if passed_count > 0 and failed_count == 0:
                summary_parts.append("所有统计指标检查规则均通过，数据分布合理。")
            elif passed_count > 0 and failed_count > 0:
                summary_parts.append(f"统计指标检查：{passed_count}项通过，{failed_count}项未通过。")
            else:
                summary_parts.append("统计指标检查未通过，数据分布存在异常。")
            
            # 警告信息
            if rule_results["warnings"]:
                summary_parts.append(f"发现{len(rule_results['warnings'])}个统计警告：{' '.join(rule_results['warnings'])}")
            
            return " ".join(summary_parts)
            
        except Exception as e:
            self.logger.error(f"生成统计表格总结失败: {str(e)}")
            return f"统计表格分析完成，但在生成总结时出现错误: {str(e)}"


# 全局统计表格规则引擎实例
table_rule_engine = TableRuleEngine() 