"""
数据加载模块测试
"""

import os
import tempfile
import shutil
import pandas as pd
import numpy as np
from unittest import TestCase
from modules.data_loader import DataLoader, DataValidationError


class TestDataLoader(TestCase):
    """测试数据加载器"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.data_loader = DataLoader()
        
        # 创建测试原始数据
        self.raw_data = pd.DataFrame({
            'id': [1, 2, 3, 4, 5],
            'name': ['产品A', '产品B', '产品C', '产品D', '产品E'],
            'value': [100.5, 150.2, 80.8, 200.1, 120.3],
            'date': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05'],
            'category': ['A类', 'B类', 'A类', 'C类', 'B类']
        })
        
        # 创建测试表格数据
        self.table_data = pd.DataFrame({
            'category': ['A类', 'B类', 'C类', '总计'],
            'count': [2, 2, 1, 5],
            'mean_value': [90.65, 135.25, 200.1, 130.38],
            'std_value': [13.9, 21.1, 0.0, 45.2],
            'cv_value': [0.153, 0.156, 0.0, 0.347],
            'min_value': [80.8, 120.3, 200.1, 80.8],
            'max_value': [100.5, 150.2, 200.1, 200.1]
        })
        
        # 保存测试文件
        self.raw_data_path = os.path.join(self.temp_dir, "test_raw_data.csv")
        self.table_data_path = os.path.join(self.temp_dir, "test_table_data.csv")
        
        self.raw_data.to_csv(self.raw_data_path, index=False, encoding='utf-8')
        self.table_data.to_csv(self.table_data_path, index=False, encoding='utf-8')
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir)
    
    def test_load_csv_file(self):
        """测试加载CSV文件"""
        df = self.data_loader.load_file(self.raw_data_path)
        
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 5)
        self.assertEqual(len(df.columns), 5)
        self.assertListEqual(list(df.columns), ['id', 'name', 'value', 'date', 'category'])
    
    def test_load_nonexistent_file(self):
        """测试加载不存在的文件"""
        with self.assertRaises(FileNotFoundError):
            self.data_loader.load_file("nonexistent_file.csv")
    
    def test_validate_raw_data(self):
        """测试验证原始数据"""
        validation_results = self.data_loader.validate_raw_data(self.raw_data)
        
        self.assertIsInstance(validation_results, dict)
        self.assertIn("is_valid", validation_results)
        self.assertIn("issues", validation_results)
        self.assertIn("statistics", validation_results)
        
        # 检查统计信息
        stats = validation_results["statistics"]
        self.assertEqual(stats["rows"], 5)
        self.assertEqual(stats["columns"], 5)
        self.assertIn("missing_values", stats)
        self.assertIn("missing_ratio", stats)
        self.assertIn("data_types", stats)
    
    def test_validate_raw_data_with_issues(self):
        """测试验证有问题的原始数据"""
        # 创建有问题的数据
        problematic_data = self.raw_data.copy()
        problematic_data.loc[0, 'value'] = np.nan  # 添加缺失值
        problematic_data.loc[1, 'value'] = 1000.0  # 添加异常值
        
        validation_results = self.data_loader.validate_raw_data(problematic_data)
        
        self.assertIsInstance(validation_results, dict)
        # 由于有缺失值和异常值，验证应该失败
        self.assertFalse(validation_results["is_valid"])
        self.assertGreater(len(validation_results["issues"]), 0)
    
    def test_validate_table_data(self):
        """测试验证表格数据"""
        validation_results = self.data_loader.validate_table_data(self.table_data)
        
        self.assertIsInstance(validation_results, dict)
        self.assertIn("is_valid", validation_results)
        self.assertIn("issues", validation_results)
        self.assertIn("statistics", validation_results)
        
        # 检查统计信息
        stats = validation_results["statistics"]
        self.assertEqual(stats["rows"], 4)
        self.assertEqual(stats["columns"], 7)
    
    def test_validate_table_data_with_issues(self):
        """测试验证有问题的表格数据"""
        # 创建有问题的表格数据
        problematic_table = self.table_data.copy()
        problematic_table.loc[0, 'min_value'] = 200.0  # 最小值大于最大值
        problematic_table.loc[0, 'max_value'] = 100.0
        
        validation_results = self.data_loader.validate_table_data(problematic_table)
        
        self.assertIsInstance(validation_results, dict)
        # 由于逻辑不一致，验证应该失败
        self.assertFalse(validation_results["is_valid"])
        self.assertGreater(len(validation_results["issues"]), 0)
    
    def test_get_file_info(self):
        """测试获取文件信息"""
        file_info = self.data_loader.get_file_info(self.raw_data_path)
        
        self.assertIsInstance(file_info, dict)
        self.assertIn("file_name", file_info)
        self.assertIn("file_path", file_info)
        self.assertIn("file_size", file_info)
        self.assertIn("file_extension", file_info)
        self.assertIn("last_modified", file_info)
        self.assertIn("rows", file_info)
        self.assertIn("columns", file_info)
        self.assertIn("column_names", file_info)
        self.assertIn("data_types", file_info)
        
        self.assertEqual(file_info["file_name"], "test_raw_data.csv")
        self.assertEqual(file_info["file_extension"], ".csv")
        self.assertEqual(file_info["rows"], 5)
        self.assertEqual(file_info["columns"], 5)
    
    def test_load_and_validate_files(self):
        """测试加载并验证文件"""
        raw_df, table_df, validation_results = self.data_loader.load_and_validate_files(
            self.raw_data_path, self.table_data_path
        )
        
        # 检查返回的DataFrame
        self.assertIsInstance(raw_df, pd.DataFrame)
        self.assertIsInstance(table_df, pd.DataFrame)
        self.assertEqual(len(raw_df), 5)
        self.assertEqual(len(table_df), 4)
        
        # 检查验证结果
        self.assertIsInstance(validation_results, dict)
        self.assertIn("raw_data", validation_results)
        self.assertIn("table_data", validation_results)
        self.assertIn("overall_valid", validation_results)
        
        # 由于测试数据是有效的，整体验证应该通过
        self.assertTrue(validation_results["overall_valid"])


if __name__ == "__main__":
    import unittest
    unittest.main() 