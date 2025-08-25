# 快速开始指南

## 环境要求

- Python 3.9+
- pip

## 安装步骤

### 1. 克隆项目
```bash
git clone <项目地址>
cd nandp
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 验证安装
```bash
# 验证配置文件
python cli.py validate-config

# 测试示例数据
python cli.py test-data --raw-data data/sample_raw_data.csv --table-data data/sample_table_data.csv
```

## 快速体验

### 方式一：命令行分析
```bash
# 使用示例数据进行分析
python cli.py analyze \
  --raw-data data/sample_raw_data.csv \
  --table-data data/sample_table_data.csv \
  --verbose
```

### 方式二：Web界面
```bash
# 启动Streamlit应用
python run_streamlit.py
```

然后在浏览器中访问 http://localhost:8501

## 使用自己的数据

### 1. 准备数据文件
- **原始数据文件**: CSV或Excel格式，包含要分析的数据
- **统计表格文件**: CSV或Excel格式，包含统计指标（如均值、标准差等）

### 2. 运行分析
```bash
python cli.py analyze \
  --raw-data your_raw_data.csv \
  --table-data your_table_data.csv \
  --output results.json
```

### 3. 查看结果
- 分析结果会显示在控制台
- 如果指定了输出文件，结果会保存到JSON文件
- 可以通过Web界面查看更详细的结果

## 配置调整

### 1. 修改配置文件
编辑 `config/config.json` 文件，调整各种阈值：

```json
{
  "data_processing": {
    "missing_value_threshold": 0.1,  // 缺失值阈值
    "outlier_threshold": 3.0         // 异常值阈值
  },
  "statistical_analysis": {
    "cv_threshold": 0.3,             // 变异系数阈值
    "mean_threshold": 100            // 均值阈值
  }
}
```

### 2. 重新加载配置
```bash
# 命令行重新加载
python cli.py validate-config

# Web界面中点击"重新加载配置"按钮
```

## 常用命令

### 会话管理
```bash
# 查看历史会话
python cli.py list-sessions

# 查看特定会话详情
python cli.py show-session <session_id>

# 删除会话
python cli.py delete-session <session_id>
```

### 数据测试
```bash
# 测试数据文件格式
python cli.py test-data --raw-data data.csv --table-data table.csv
```

### 配置管理
```bash
# 验证配置文件
python cli.py validate-config

# 使用自定义配置文件
python cli.py analyze --config custom_config.json --raw-data data.csv --table-data table.csv
```

## 故障排除

### 1. 依赖安装问题
```bash
# 升级pip
pip install --upgrade pip

# 重新安装依赖
pip install -r requirements.txt --force-reinstall
```

### 2. 数据格式问题
- 确保CSV文件使用UTF-8编码
- 检查Excel文件是否损坏
- 验证数据列名是否符合要求

### 3. 配置问题
```bash
# 验证配置文件语法
python cli.py validate-config

# 查看详细错误信息
python cli.py analyze --raw-data data.csv --table-data table.csv --verbose
```

### 4. 日志查看
```bash
# 查看最新日志
tail -f logs/app_$(date +%Y%m%d).log
```

## 示例数据说明

### 原始数据格式
```csv
id,name,value,date,category
1,产品A,100.5,2024-01-01,A类
2,产品B,150.2,2024-01-02,B类
...
```

### 统计表格格式
```csv
category,count,mean_value,std_value,cv_value,min_value,max_value
A类,4,91.9,8.2,0.089,80.8,100.5
B类,3,126.97,20.0,0.157,110.4,150.2
...
```

## 下一步

1. 熟悉基本功能后，可以尝试调整配置文件中的阈值
2. 使用自己的数据文件进行测试
3. 探索Web界面的更多功能
4. 查看项目文档了解高级功能

## 获取帮助

- 查看 `PROJECT_SUMMARY.md` 了解项目详情
- 查看 `README.md` 了解项目结构
- 运行 `python cli.py --help` 查看命令行帮助 