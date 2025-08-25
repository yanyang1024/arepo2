# 快速参考卡片

## 🎯 核心修改位置

### 1. 固定规则修改
| 修改内容 | 文件位置 | 关键方法 |
|---------|---------|---------|
| 规则阈值 | `config/config.json` | `data_processing.data_quality_rules` |
| 规则逻辑 | `modules/raw_data_rules.py` | `_evaluate_*_rule()` |
| 统计规则 | `modules/table_rules.py` | `_evaluate_*_rule()` |

### 2. 大模型集成
| 修改内容 | 文件位置 | 关键方法 |
|---------|---------|---------|
| 硬编码替换 | `modules/llm_summarizer.py` | `generate_summary()` |
| API配置 | `config/config.json` | `llm_config` |
| 提示词模板 | `config/config.json` | `llm_prompts` |

### 3. 文本模板修改
| 修改内容 | 文件位置 | 关键方法 |
|---------|---------|---------|
| 固定规则文本 | `modules/raw_data_rules.py` | `generate_raw_data_summary()` |
| 统计规则文本 | `modules/table_rules.py` | `generate_table_summary()` |
| 硬编码模板 | `modules/llm_summarizer.py` | `__init__()` 中的模板定义 |
| 配置模板 | `config/config.json` | `llm_prompts.summary_template` |

## 📋 数据格式规范

### 原始数据格式
```python
# 必需: pandas.DataFrame
# 建议: 包含数值列
df = pd.DataFrame({
    'id': [1, 2, 3],
    'name': ['A', 'B', 'C'],
    'value': [100.5, 150.2, 80.8],
    'category': ['A类', 'B类', 'A类']
})
```

### 统计表格格式
```python
# 必需列: category, count, mean_value, std_value, cv_value, min_value, max_value
df = pd.DataFrame({
    'category': ['A类', 'B类'],
    'count': [4, 3],
    'mean_value': [91.9, 126.97],
    'std_value': [8.2, 20.0],
    'cv_value': [0.089, 0.157],
    'min_value': [80.8, 110.4],
    'max_value': [100.5, 150.2]
})
```

## 🔧 常用命令

### 配置管理
```bash
# 验证配置
python cli.py validate-config

# 测试数据
python cli.py test-data --raw-data data.csv --table-data table.csv
```

### 分析执行
```bash
# 命令行分析
python cli.py analyze --raw-data data.csv --table-data table.csv --verbose

# Web界面
python run_streamlit.py
```

### 会话管理
```bash
# 查看历史
python cli.py list-sessions

# 查看详情
python cli.py show-session <session_id>

# 删除会话
python cli.py delete-session <session_id>
```

## ⚠️ 重要注意事项

### 1. 数据类型处理
- **numpy类型**: 需要转换为Python原生类型
- **pandas类型**: DataFrame需要转换为字典
- **JSON序列化**: 使用 `default=str` 或自定义序列化函数

### 2. 配置修改
- 修改后必须运行 `python cli.py validate-config`
- 规则名称必须唯一
- 阈值设置要符合业务逻辑

### 3. 测试验证
- 修改后运行对应测试: `python -m pytest tests/test_*.py`
- 确保所有58个测试通过
- 关注日志文件中的错误信息

## 🚀 扩展开发模板

### 添加新规则
```python
# 1. 在 config.json 中添加规则
{
  "data_processing": {
    "data_quality_rules": [
      {
        "name": "新规则名称",
        "threshold": 0.5,
        "action": "warn"
      }
    ]
  }
}

# 2. 在规则引擎中添加处理逻辑
def _evaluate_new_rule(self, df: pd.DataFrame, rule, session_id: str):
    # 实现新规则逻辑
    pass
```

### 添加新模块
```python
# 1. 创建新模块文件
# modules/new_analyzer.py

# 2. 在主流程中集成
from modules.new_analyzer import NewAnalyzer
analyzer = NewAnalyzer()
results = analyzer.analyze(data)
```

### 添加新输出格式
```python
# 1. 创建输出器
class NewFormatter:
    def format_results(self, results: Dict[str, Any]) -> bytes:
        pass

# 2. 在CLI中集成
@app.command()
def export_new_format():
    pass
```

## 📊 结果格式示例

### 规则评估结果
```python
{
    "passed_rules": [
        {
            "rule_name": "数据完整性检查",
            "passed": True,
            "summary_text": "检查通过",
            "details": {"missing_ratio": 0.0}
        }
    ],
    "failed_rules": [],
    "warnings": [],
    "summary_texts": ["检查通过"]
}
```

### LLM总结结果
```python
{
    "summary": "完整报告文本",
    "sections": {
        "data_quality_assessment": "质量评估",
        "statistical_analysis": "统计分析",
        "business_insights": "业务洞察"
    },
    "quality_level": "good_quality",
    "metadata": {
        "session_id": "uuid",
        "generation_method": "hardcoded"
    }
}
```

## 🔍 调试技巧

### 日志查看
```bash
# 查看最新日志
tail -f logs/app_$(date +%Y%m%d).log

# 启用详细日志
export LOG_LEVEL=DEBUG
python cli.py analyze --verbose
```

### 错误排查
```bash
# 配置问题
python cli.py validate-config

# 数据格式问题
python cli.py test-data --raw-data data.csv --table-data table.csv

# 依赖问题
pip install -r requirements.txt --force-reinstall
```

## 📚 相关文档

- **详细开发指南**: `DEVELOPMENT_GUIDE.md`
- **项目总结**: `PROJECT_SUMMARY.md`
- **快速开始**: `QUICKSTART.md`
- **项目说明**: `README.md`

---

*最后更新: 2024-08-26* 