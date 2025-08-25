"""
LLM总结模块（硬编码版）
初版使用硬编码方式生成总结，后续可替换为真实的大模型调用
"""

import random
from typing import Dict, Any, List
from modules.logger import log_manager
from modules.config_manager import config_manager


class LLMSummarizer:
    """LLM总结器（硬编码版）"""
    
    def __init__(self):
        """初始化LLM总结器"""
        self.logger = log_manager.get_logger("LLMSummarizer")
        
        # 硬编码的总结模板
        self.summary_templates = {
            "good_quality": [
                "基于数据分析结果，数据质量良好，统计指标合理。建议继续保持当前的数据收集和处理标准。",
                "综合分析显示，数据完整性高，统计特征稳定。可以信赖当前的分析结果进行业务决策。",
                "数据质量评估通过，统计分布合理。建议基于现有分析结果制定相应的业务策略。"
            ],
            "moderate_quality": [
                "数据分析结果显示部分指标存在异常，建议进一步检查数据来源和处理流程。",
                "统计指标显示数据质量中等，存在一些需要注意的问题。建议优化数据收集方法。",
                "综合分析发现数据存在一些质量问题，需要关注异常指标并进行相应调整。"
            ],
            "poor_quality": [
                "数据分析发现较多质量问题，建议重新检查数据收集和处理流程，确保数据准确性。",
                "统计指标显示数据质量较差，存在明显的异常情况。建议暂停相关业务决策，优先解决数据问题。",
                "数据质量评估未通过，存在严重的统计异常。建议立即进行数据质量改进工作。"
            ]
        }
        
        # 业务洞察模板
        self.insight_templates = {
            "positive": [
                "从业务角度看，数据表现良好，可以支持积极的业务发展策略。",
                "基于统计结果，业务指标健康，建议继续保持当前的发展方向。",
                "数据分析支持积极的业务决策，各项指标都在合理范围内。"
            ],
            "neutral": [
                "业务指标表现一般，建议关注数据趋势变化，适时调整业务策略。",
                "统计结果显示业务状况稳定，建议保持现状并持续监控关键指标。",
                "基于当前数据，业务发展平稳，建议继续观察并做好风险控制。"
            ],
            "negative": [
                "业务指标显示存在风险，建议及时调整策略并加强风险管控。",
                "数据分析发现业务问题，建议立即采取改进措施。",
                "统计结果提示业务风险，需要重点关注并制定应对方案。"
            ]
        }
    
    def generate_summary(self, raw_data_summary: str, table_summary: str, session_id: str) -> Dict[str, Any]:
        """
        生成综合分析总结
        
        Args:
            raw_data_summary: 原始数据总结
            table_summary: 表格数据总结
            session_id: 会话ID
            
        Returns:
            总结结果字典
        """
        try:
            self.logger.info(f"开始生成LLM总结，会话ID: {session_id}")
            
            # 分析数据质量状况
            quality_level = self._assess_data_quality(raw_data_summary, table_summary)
            
            # 生成数据质量评估
            data_quality_text = self._generate_data_quality_assessment(quality_level)
            
            # 生成统计特征分析
            statistical_analysis = self._generate_statistical_analysis(raw_data_summary, table_summary)
            
            # 生成业务洞察
            business_insights = self._generate_business_insights(quality_level, raw_data_summary, table_summary)
            
            # 组合最终总结
            final_summary = self._combine_summary_parts(data_quality_text, statistical_analysis, business_insights)
            
            result = {
                "summary": final_summary,
                "sections": {
                    "data_quality_assessment": data_quality_text,
                    "statistical_analysis": statistical_analysis,
                    "business_insights": business_insights
                },
                "quality_level": quality_level,
                "metadata": {
                    "session_id": session_id,
                    "generation_method": "hardcoded",
                    "template_used": quality_level
                }
            }
            
            self.logger.info(f"LLM总结生成完成，会话ID: {session_id}")
            return result
            
        except Exception as e:
            self.logger.error(f"生成LLM总结失败: {str(e)}")
            return {
                "summary": f"总结生成失败: {str(e)}",
                "sections": {},
                "quality_level": "error",
                "metadata": {
                    "session_id": session_id,
                    "generation_method": "hardcoded",
                    "error": str(e)
                }
            }
    
    def _assess_data_quality(self, raw_data_summary: str, table_summary: str) -> str:
        """
        评估数据质量水平
        
        Args:
            raw_data_summary: 原始数据总结
            table_summary: 表格数据总结
            
        Returns:
            质量水平: 'good_quality', 'moderate_quality', 'poor_quality'
        """
        # 简单的关键词匹配来判断质量水平
        negative_keywords = ['未通过', '失败', '错误', '异常', '问题', '警告', '缺失', '重复']
        positive_keywords = ['通过', '良好', '合理', '正常', '成功']
        
        raw_negative_count = sum(1 for keyword in negative_keywords if keyword in raw_data_summary)
        table_negative_count = sum(1 for keyword in negative_keywords if keyword in table_summary)
        raw_positive_count = sum(1 for keyword in positive_keywords if keyword in raw_data_summary)
        table_positive_count = sum(1 for keyword in positive_keywords if keyword in table_summary)
        
        total_negative = raw_negative_count + table_negative_count
        total_positive = raw_positive_count + table_positive_count
        
        if total_negative == 0 and total_positive > 0:
            return "good_quality"
        elif total_negative <= 2:
            return "moderate_quality"
        else:
            return "poor_quality"
    
    def _generate_data_quality_assessment(self, quality_level: str) -> str:
        """
        生成数据质量评估文本
        
        Args:
            quality_level: 质量水平
            
        Returns:
            数据质量评估文本
        """
        templates = self.summary_templates[quality_level]
        return random.choice(templates)
    
    def _generate_statistical_analysis(self, raw_data_summary: str, table_summary: str) -> str:
        """
        生成统计特征分析文本
        
        Args:
            raw_data_summary: 原始数据总结
            table_summary: 表格数据总结
            
        Returns:
            统计特征分析文本
        """
        # 提取关键统计信息
        analysis_parts = []
        
        # 从原始数据总结中提取信息
        if "包含" in raw_data_summary and "行" in raw_data_summary:
            analysis_parts.append("数据规模适中，样本量充足。")
        
        if "数值列统计" in raw_data_summary:
            analysis_parts.append("数值型变量分布合理，统计特征明显。")
        
        # 从表格总结中提取信息
        if "变异系数" in table_summary:
            if "通过" in table_summary:
                analysis_parts.append("各分类变异系数在合理范围内，数据稳定性良好。")
            else:
                analysis_parts.append("部分分类变异系数偏高，数据波动较大。")
        
        if "均值" in table_summary:
            if "通过" in table_summary:
                analysis_parts.append("各分类均值分布合理，数据集中趋势明显。")
            else:
                analysis_parts.append("部分分类均值异常，需要关注数据分布。")
        
        if not analysis_parts:
            analysis_parts.append("统计特征分析显示数据具有一定的规律性和代表性。")
        
        return " ".join(analysis_parts)
    
    def _generate_business_insights(self, quality_level: str, raw_data_summary: str, table_summary: str) -> str:
        """
        生成业务洞察文本
        
        Args:
            quality_level: 质量水平
            raw_data_summary: 原始数据总结
            table_summary: 表格数据总结
            
        Returns:
            业务洞察文本
        """
        # 根据质量水平选择洞察模板
        if quality_level == "good_quality":
            insight_templates = self.insight_templates["positive"]
        elif quality_level == "moderate_quality":
            insight_templates = self.insight_templates["neutral"]
        else:
            insight_templates = self.insight_templates["negative"]
        
        base_insight = random.choice(insight_templates)
        
        # 添加具体的业务建议
        specific_advice = self._generate_specific_advice(quality_level, raw_data_summary, table_summary)
        
        return f"{base_insight} {specific_advice}"
    
    def _generate_specific_advice(self, quality_level: str, raw_data_summary: str, table_summary: str) -> str:
        """
        生成具体业务建议
        
        Args:
            quality_level: 质量水平
            raw_data_summary: 原始数据总结
            table_summary: 表格数据总结
            
        Returns:
            具体业务建议
        """
        advice_parts = []
        
        if quality_level == "good_quality":
            advice_parts.append("建议基于当前分析结果制定长期业务策略。")
            advice_parts.append("可以信赖数据质量进行重要业务决策。")
        elif quality_level == "moderate_quality":
            advice_parts.append("建议在决策时考虑数据质量的不确定性。")
            advice_parts.append("需要定期监控数据质量指标。")
        else:
            advice_parts.append("建议优先解决数据质量问题，再考虑业务决策。")
            advice_parts.append("需要建立更严格的数据质量控制流程。")
        
        return " ".join(advice_parts)
    
    def _combine_summary_parts(self, data_quality: str, statistical_analysis: str, business_insights: str) -> str:
        """
        组合总结各部分
        
        Args:
            data_quality: 数据质量评估
            statistical_analysis: 统计特征分析
            business_insights: 业务洞察
            
        Returns:
            组合后的完整总结
        """
        # 获取配置中的总结模板
        config = config_manager.get_llm_prompts_config()
        if config and config.summary_template:
            template = config.summary_template
            # 检查模板是否包含业务洞察占位符
            if "{business_insights}" in template:
                return template.format(
                    raw_data_summary=data_quality,
                    table_summary=statistical_analysis,
                    business_insights=business_insights
                )
            else:
                return template.format(
                    raw_data_summary=data_quality,
                    table_summary=statistical_analysis
                )
        else:
            # 使用默认模板
            return f"""
综合分析报告：

【数据质量评估】
{data_quality}

【统计特征分析】
{statistical_analysis}

【业务洞察建议】
{business_insights}

本报告基于数据分析结果生成，仅供参考。
            """.strip()
    
    def generate_context_background(self) -> str:
        """
        生成上下文背景信息
        
        Returns:
            上下文背景文本
        """
        config = config_manager.get_llm_prompts_config()
        if config and config.context_background:
            return config.context_background
        else:
            return """
这是一个数据分析项目，主要关注数据质量评估和统计特征分析。
项目背景包括数据完整性检查、异常值检测、统计指标计算等。
分析结果将用于支持业务决策和策略制定。
            """.strip()


# 全局LLM总结器实例
llm_summarizer = LLMSummarizer() 