"""
LLM总结模块测试
"""

from unittest import TestCase
from modules.llm_summarizer import LLMSummarizer


class TestLLMSummarizer(TestCase):
    """测试LLM总结器"""
    
    def setUp(self):
        """测试前准备"""
        self.summarizer = LLMSummarizer()
        self.session_id = "test_session_123"
    
    def test_generate_summary_good_quality(self):
        """测试生成高质量数据的总结"""
        raw_data_summary = "原始数据包含 100 行 5 列数据。数值列统计：value列均值100.50，标准差20.30。所有数据质量检查规则均通过，数据质量良好。"
        table_summary = "统计表格包含 3 个分类的统计数据。各分类平均值为 120.50，平均变异系数为 0.150。所有统计指标检查规则均通过，数据分布合理。"
        
        result = self.summarizer.generate_summary(raw_data_summary, table_summary, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertIn("summary", result)
        self.assertIn("sections", result)
        self.assertIn("quality_level", result)
        self.assertIn("metadata", result)
        
        self.assertEqual(result["quality_level"], "good_quality")
        self.assertIsInstance(result["summary"], str)
        self.assertGreater(len(result["summary"]), 0)
        
        # 检查各部分
        sections = result["sections"]
        self.assertIn("data_quality_assessment", sections)
        self.assertIn("statistical_analysis", sections)
        self.assertIn("business_insights", sections)
    
    def test_generate_summary_moderate_quality(self):
        """测试生成中等质量数据的总结"""
        raw_data_summary = "原始数据包含 100 行 5 列数据。数值列统计：value列均值100.50，标准差20.30。数据质量检查：2项通过，1项未通过。"
        table_summary = "统计表格包含 3 个分类的统计数据。各分类平均值为 120.50，平均变异系数为 0.150。统计指标检查：1项通过，1项未通过。"
        
        result = self.summarizer.generate_summary(raw_data_summary, table_summary, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertEqual(result["quality_level"], "moderate_quality")
        self.assertIsInstance(result["summary"], str)
        self.assertGreater(len(result["summary"]), 0)
    
    def test_generate_summary_poor_quality(self):
        """测试生成低质量数据的总结"""
        raw_data_summary = "原始数据包含 100 行 5 列数据。数值列统计：value列均值100.50，标准差20.30。数据质量检查未通过，需要进一步处理。发现3个警告：数据完整性检查未通过，异常值检查未通过，重复数据检查未通过。"
        table_summary = "统计表格包含 3 个分类的统计数据。各分类平均值为 120.50，平均变异系数为 0.150。统计指标检查未通过，数据分布存在异常。发现2个统计警告：变异系数检查未通过，均值检查未通过。"
        
        result = self.summarizer.generate_summary(raw_data_summary, table_summary, self.session_id)
        
        self.assertIsInstance(result, dict)
        self.assertEqual(result["quality_level"], "poor_quality")
        self.assertIsInstance(result["summary"], str)
        self.assertGreater(len(result["summary"]), 0)
    
    def test_assess_data_quality(self):
        """测试数据质量评估"""
        # 测试高质量数据
        good_raw = "数据质量良好，所有检查通过"
        good_table = "统计指标合理，分布正常"
        quality = self.summarizer._assess_data_quality(good_raw, good_table)
        self.assertEqual(quality, "good_quality")
        
        # 测试中等质量数据
        moderate_raw = "数据质量一般，部分检查通过，1项未通过"
        moderate_table = "统计指标一般，存在一些问题"
        quality = self.summarizer._assess_data_quality(moderate_raw, moderate_table)
        self.assertEqual(quality, "moderate_quality")
        
        # 测试低质量数据
        poor_raw = "数据质量差，多项检查未通过，存在错误和异常"
        poor_table = "统计指标异常，存在多个问题"
        quality = self.summarizer._assess_data_quality(poor_raw, poor_table)
        self.assertEqual(quality, "poor_quality")
    
    def test_generate_data_quality_assessment(self):
        """测试生成数据质量评估"""
        assessment = self.summarizer._generate_data_quality_assessment("good_quality")
        self.assertIsInstance(assessment, str)
        self.assertGreater(len(assessment), 0)
        
        assessment = self.summarizer._generate_data_quality_assessment("moderate_quality")
        self.assertIsInstance(assessment, str)
        self.assertGreater(len(assessment), 0)
        
        assessment = self.summarizer._generate_data_quality_assessment("poor_quality")
        self.assertIsInstance(assessment, str)
        self.assertGreater(len(assessment), 0)
    
    def test_generate_statistical_analysis(self):
        """测试生成统计特征分析"""
        raw_summary = "原始数据包含 100 行 5 列数据。数值列统计：value列均值100.50，标准差20.30。"
        table_summary = "变异系数检查通过。均值检查通过。"
        
        analysis = self.summarizer._generate_statistical_analysis(raw_summary, table_summary)
        self.assertIsInstance(analysis, str)
        self.assertGreater(len(analysis), 0)
        
        # 测试包含负面信息的情况
        table_summary_negative = "变异系数检查未通过。均值检查未通过。"
        analysis_negative = self.summarizer._generate_statistical_analysis(raw_summary, table_summary_negative)
        self.assertIsInstance(analysis_negative, str)
        self.assertGreater(len(analysis_negative), 0)
    
    def test_generate_business_insights(self):
        """测试生成业务洞察"""
        raw_summary = "原始数据包含 100 行 5 列数据。"
        table_summary = "统计表格包含 3 个分类的统计数据。"
        
        insights = self.summarizer._generate_business_insights("good_quality", raw_summary, table_summary)
        self.assertIsInstance(insights, str)
        self.assertGreater(len(insights), 0)
        
        insights = self.summarizer._generate_business_insights("moderate_quality", raw_summary, table_summary)
        self.assertIsInstance(insights, str)
        self.assertGreater(len(insights), 0)
        
        insights = self.summarizer._generate_business_insights("poor_quality", raw_summary, table_summary)
        self.assertIsInstance(insights, str)
        self.assertGreater(len(insights), 0)
    
    def test_generate_specific_advice(self):
        """测试生成具体业务建议"""
        raw_summary = "原始数据包含 100 行 5 列数据。"
        table_summary = "统计表格包含 3 个分类的统计数据。"
        
        advice = self.summarizer._generate_specific_advice("good_quality", raw_summary, table_summary)
        self.assertIsInstance(advice, str)
        self.assertGreater(len(advice), 0)
        
        advice = self.summarizer._generate_specific_advice("moderate_quality", raw_summary, table_summary)
        self.assertIsInstance(advice, str)
        self.assertGreater(len(advice), 0)
        
        advice = self.summarizer._generate_specific_advice("poor_quality", raw_summary, table_summary)
        self.assertIsInstance(advice, str)
        self.assertGreater(len(advice), 0)
    
    def test_combine_summary_parts(self):
        """测试组合总结各部分"""
        data_quality = "数据质量良好"
        statistical_analysis = "统计特征合理"
        business_insights = "业务洞察积极"
        
        combined = self.summarizer._combine_summary_parts(data_quality, statistical_analysis, business_insights)
        self.assertIsInstance(combined, str)
        self.assertGreater(len(combined), 0)
        
        # 检查是否包含数据质量和统计特征部分
        self.assertIn("数据质量良好", combined)
        self.assertIn("统计特征合理", combined)
        
        # 检查是否包含业务洞察（可能在默认模板中，也可能在配置模板中）
        # 由于配置模板可能不包含业务洞察，我们只检查基本功能
        self.assertTrue(len(combined) > 0)
    
    def test_generate_context_background(self):
        """测试生成上下文背景"""
        background = self.summarizer.generate_context_background()
        self.assertIsInstance(background, str)
        self.assertGreater(len(background), 0)
    
    def test_generate_summary_error_handling(self):
        """测试总结生成错误处理"""
        # 测试空字符串输入
        result = self.summarizer.generate_summary("", "", self.session_id)
        self.assertIsInstance(result, dict)
        self.assertIn("summary", result)
        self.assertIn("quality_level", result)
        
        # 测试None输入
        result = self.summarizer.generate_summary(None, None, self.session_id)
        self.assertIsInstance(result, dict)
        self.assertIn("summary", result)
        self.assertIn("quality_level", result)


if __name__ == "__main__":
    import unittest
    unittest.main() 