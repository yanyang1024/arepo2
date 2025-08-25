# 项目开发指南 - 修改、扩展和使用说明

## 目录
1. [规则修改指南](#规则修改指南)
2. [大模型集成指南](#大模型集成指南)
3. [文本模板修改指南](#文本模板修改指南)
4. [模块输入输出规范](#模块输入输出规范)
5. [扩展开发指南](#扩展开发指南)
6. [使用说明](#使用说明)

---

## 规则修改指南

### 1. 固定规则修改位置

#### 1.1 配置文件修改 (`config/config.json`)
```json
{
  "data_processing": {
    "missing_value_threshold": 0.1,  // 修改缺失值阈值
    "outlier_threshold": 3.0,        // 修改异常值阈值
    "data_quality_rules": [
      {
        "name": "数据完整性检查",
        "description": "检查缺失值比例是否超过阈值",
        "threshold": 0.1,            // 修改规则阈值
        "action": "warn"             // 修改动作类型
      }
    ]
  },
  "statistical_analysis": {
    "cv_threshold": 0.3,             // 修改变异系数阈值
    "mean_threshold": 100,           // 修改均值阈值
    "table_rules": [
      {
        "name": "变异系数检查",
        "threshold": 0.3,            // 修改规则阈值
        "action": "warn"
      }
    ]
  }
}
```

#### 1.2 规则逻辑修改位置

**原始数据规则**: `modules/raw_data_rules.py`
- `_evaluate_completeness_rule()`: 数据完整性检查逻辑
- `_evaluate_outlier_rule()`: 异常值检查逻辑
- `_evaluate_duplicate_rule()`: 重复数据检查逻辑
- `_evaluate_generic_rule()`: 通用规则评估逻辑

**统计表格规则**: `modules/table_rules.py`
- `_evaluate_cv_rule()`: 变异系数检查逻辑
- `_evaluate_mean_rule()`: 均值检查逻辑
- `_evaluate_std_rule()`: 标准差检查逻辑
- `_evaluate_count_rule()`: 样本数检查逻辑

#### 1.3 修改注意事项

1. **配置验证**: 修改配置后运行 `python cli.py validate-config` 验证
2. **阈值合理性**: 确保阈值设置符合业务逻辑
3. **规则命名**: 保持规则名称的唯一性和描述性
4. **动作类型**: `warn`(警告) 或 `error`(错误)
5. **测试覆盖**: 修改后运行对应测试 `python -m pytest tests/test_raw_data_rules.py`

### 2. 添加新规则

#### 2.1 在配置文件中添加规则
```json
{
  "data_processing": {
    "data_quality_rules": [
      {
        "name": "新规则名称",
        "description": "规则描述",
        "threshold": 0.5,
        "action": "warn",
        "rule_type": "custom"  // 自定义规则类型
      }
    ]
  }
}
```

#### 2.2 在规则引擎中添加处理逻辑
```python
# 在 _evaluate_single_rule() 方法中添加
if "新规则名称" in rule_name:
    return self._evaluate_custom_rule(df, rule, session_id)

# 添加新的评估方法
def _evaluate_custom_rule(self, df: pd.DataFrame, rule, session_id: str):
    # 实现新规则的评估逻辑
    pass
```

---

## 大模型集成指南

### 1. 修改位置

**主要修改文件**: `modules/llm_summarizer.py`

#### 1.1 替换硬编码逻辑
```python
# 当前硬编码位置
class LLMSummarizer:
    def __init__(self):
        # 硬编码的总结模板
        self.summary_templates = {...}
    
    def generate_summary(self, raw_data_summary: str, table_summary: str, session_id: str):
        # 硬编码的总结生成逻辑
        quality_level = self._assess_data_quality(raw_data_summary, table_summary)
        # ...
```

#### 1.2 集成真实大模型
```python
# 修改后的结构
class LLMSummarizer:
    def __init__(self):
        self.llm_client = self._init_llm_client()
        self.prompts = self._load_prompts()
    
    def _init_llm_client(self):
        # 初始化大模型客户端
        # 例如: OpenAI, 本地模型等
        pass
    
    def generate_summary(self, raw_data_summary: str, table_summary: str, session_id: str):
        # 调用真实大模型API
        prompt = self._build_prompt(raw_data_summary, table_summary)
        response = self.llm_client.generate(prompt)
        return self._parse_response(response)
```

### 2. 配置修改

#### 2.1 在配置文件中添加LLM配置
```json
{
  "llm_config": {
    "model_name": "gpt-3.5-turbo",
    "api_key": "your-api-key",
    "max_tokens": 1000,
    "temperature": 0.7,
    "prompts": {
      "summary_prompt": "基于以下数据分析结果生成总结...",
      "quality_assessment_prompt": "评估数据质量...",
      "business_insight_prompt": "生成业务洞察..."
    }
  }
}
```

#### 2.2 添加环境变量支持
```python
# 在 config_manager.py 中添加
import os

class LLMConfig(BaseModel):
    model_name: str
    api_key: str = os.getenv("LLM_API_KEY", "")
    max_tokens: int = 1000
    temperature: float = 0.7
```

### 3. 集成步骤

1. **选择大模型**: OpenAI GPT, 本地模型, 其他API
2. **安装依赖**: `pip install openai` 或其他SDK
3. **配置API**: 设置API密钥和模型参数
4. **修改提示词**: 在配置文件中定义提示词模板
5. **错误处理**: 添加API调用异常处理
6. **测试验证**: 运行测试确保功能正常

---

## 文本模板修改指南

### 1. 固定规则结论文段修改

#### 1.1 原始数据规则文本
**位置**: `modules/raw_data_rules.py` 中的 `generate_raw_data_summary()` 方法

```python
def generate_raw_data_summary(self, results: Dict[str, Any], df: pd.DataFrame) -> str:
    # 修改这里的文本生成逻辑
    summary_parts = []
    
    # 数据规模描述
    summary_parts.append(f"原始数据包含 {df.shape[0]} 行 {df.shape[1]} 列数据。")
    
    # 数值列统计描述
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        mean_val = df[col].mean()
        std_val = df[col].std()
        summary_parts.append(f"{col}列均值{mean_val:.2f}，标准差{std_val:.2f}")
    
    # 规则评估结果描述
    if results["failed_rules"]:
        summary_parts.append("部分数据质量检查规则未通过，需要关注数据质量问题。")
    else:
        summary_parts.append("所有数据质量检查规则均通过，数据质量良好。")
    
    return " ".join(summary_parts)
```

#### 1.2 统计表格规则文本
**位置**: `modules/table_rules.py` 中的 `generate_table_summary()` 方法

```python
def generate_table_summary(self, results: Dict[str, Any], df: pd.DataFrame) -> str:
    # 修改这里的文本生成逻辑
    summary_parts = []
    
    # 表格规模描述
    summary_parts.append(f"统计表格包含 {len(df)} 个分类的统计数据。")
    
    # 统计指标描述
    if 'mean_value' in df.columns:
        avg_mean = df['mean_value'].mean()
        summary_parts.append(f"各分类平均值为 {avg_mean:.2f}")
    
    if 'cv_value' in df.columns:
        avg_cv = df['cv_value'].mean()
        summary_parts.append(f"平均变异系数为 {avg_cv:.3f}")
    
    # 规则评估结果描述
    if results["failed_rules"]:
        summary_parts.append("部分统计指标检查规则未通过，数据分布需要关注。")
    else:
        summary_parts.append("所有统计指标检查规则均通过，数据分布合理。")
    
    return " ".join(summary_parts)
```

### 2. 灵活规则参考文段修改

#### 2.1 配置文件中的提示词模板
**位置**: `config/config.json` 中的 `llm_prompts` 部分

```json
{
  "llm_prompts": {
    "summary_template": "基于以下数据分析和统计结果，请生成一份综合分析报告：\n\n原始数据分析结果：{raw_data_summary}\n\n统计表格分析结果：{table_summary}\n\n请从数据质量、统计特征、业务洞察等方面进行总结。",
    "context_background": "这是一个数据分析项目，主要关注数据质量评估和统计特征分析。项目背景包括数据完整性检查、异常值检测、统计指标计算等。",
    "quality_assessment_prompt": "请评估以下数据的质量状况：{data_info}",
    "business_insight_prompt": "基于统计结果，请提供业务洞察和建议：{statistics}"
  }
}
```

#### 2.2 硬编码模板修改
**位置**: `modules/llm_summarizer.py` 中的模板定义

```python
class LLMSummarizer:
    def __init__(self):
        # 修改硬编码的总结模板
        self.summary_templates = {
            "good_quality": [
                "基于数据分析结果，数据质量良好，统计指标合理。建议继续保持当前的数据收集和处理标准。",
                # 添加更多模板...
            ],
            "moderate_quality": [
                "数据分析结果显示部分指标存在异常，建议进一步检查数据来源和处理流程。",
                # 添加更多模板...
            ]
        }
        
        # 修改业务洞察模板
        self.insight_templates = {
            "positive": [
                "从业务角度看，数据表现良好，可以支持积极的业务发展策略。",
                # 添加更多模板...
            ]
        }
```

### 3. 大模型生成格式文段修改

#### 3.1 输出格式配置
**位置**: `config/config.json` 中的 `output_formats` 部分

```json
{
  "output_formats": {
    "summary_sections": [
      "数据质量评估",
      "统计特征分析", 
      "业务洞察建议",
      "风险提示",           // 添加新章节
      "改进建议"           // 添加新章节
    ],
    "output_template": {
      "format": "markdown",
      "include_metadata": true,
      "include_timestamp": true
    }
  }
}
```

#### 3.2 总结组合逻辑修改
**位置**: `modules/llm_summarizer.py` 中的 `_combine_summary_parts()` 方法

```python
def _combine_summary_parts(self, data_quality_text: str, statistical_analysis: str, business_insights: str) -> str:
    # 获取配置的模板
    config = config_manager.get_llm_prompts_config()
    
    if config and config.summary_template:
        # 检查模板是否包含所有占位符
        if "{business_insights}" in config.summary_template:
            return config.summary_template.format(
                raw_data_summary=data_quality_text,
                table_summary=statistical_analysis,
                business_insights=business_insights
            )
    
    # 默认模板
    return f"""## 数据分析综合报告

### 数据质量评估
{data_quality_text}

### 统计特征分析
{statistical_analysis}

### 业务洞察建议
{business_insights}

---
*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
```

---

## 模块输入输出规范

### 1. 数据格式规范

#### 1.1 原始数据格式
```python
# 输入: pandas.DataFrame
# 必需列: 无特定要求，但建议包含数值列
# 数据类型: 支持混合类型
# 示例:
df = pd.DataFrame({
    'id': [1, 2, 3],
    'name': ['A', 'B', 'C'],
    'value': [100.5, 150.2, 80.8],
    'date': ['2024-01-01', '2024-01-02', '2024-01-03'],
    'category': ['A类', 'B类', 'A类']
})
```

#### 1.2 统计表格格式
```python
# 输入: pandas.DataFrame
# 必需列: category, count, mean_value, std_value, cv_value, min_value, max_value
# 数据类型: category(str), 其他(numeric)
# 示例:
df = pd.DataFrame({
    'category': ['A类', 'B类', 'C类'],
    'count': [4, 3, 3],
    'mean_value': [91.9, 126.97, 168.1],
    'std_value': [8.2, 20.0, 15.5],
    'cv_value': [0.089, 0.157, 0.092],
    'min_value': [80.8, 110.4, 150.0],
    'max_value': [100.5, 150.2, 185.0]
})
```

### 2. 规则评估结果格式

#### 2.1 原始数据规则结果
```python
{
    "passed_rules": [
        {
            "rule_name": "数据完整性检查",
            "passed": True,
            "summary_text": "数据完整性检查通过，缺失值比例低于阈值",
            "details": {
                "missing_ratio": 0.0,
                "threshold": 0.1
            }
        }
    ],
    "failed_rules": [],
    "warnings": [],
    "summary_texts": ["数据完整性检查通过，缺失值比例低于阈值"]
}
```

#### 2.2 统计表格规则结果
```python
{
    "passed_rules": [
        {
            "rule_name": "变异系数检查",
            "passed": True,
            "summary_text": "变异系数检查通过，所有分类变异系数均在合理范围内",
            "details": {
                "high_cv_rows": [],
                "threshold": 0.3
            }
        }
    ],
    "failed_rules": [],
    "warnings": [],
    "summary_texts": ["变异系数检查通过，所有分类变异系数均在合理范围内"]
}
```

### 3. LLM总结结果格式

```python
{
    "summary": "完整的综合分析报告文本",
    "sections": {
        "data_quality_assessment": "数据质量评估文本",
        "statistical_analysis": "统计特征分析文本",
        "business_insights": "业务洞察文本"
    },
    "quality_level": "good_quality",  # good_quality, moderate_quality, poor_quality
    "metadata": {
        "session_id": "uuid",
        "generation_method": "hardcoded",  # 或 "llm_api"
        "template_used": "good_quality"
    }
}
```

### 4. 会话数据格式

```python
{
    "session_id": "uuid",
    "status": "completed",  # created, processing, completed, failed
    "created_at": "2024-01-01T10:00:00",
    "updated_at": "2024-01-01T10:05:00",
    "raw_data_file": "data.csv",
    "table_data_file": "table.csv",
    "intermediate_results": {
        "raw_data_validation": {...},
        "table_data_validation": {...},
        "raw_data_rules": {...},
        "table_rules": {...}
    },
    "final_results": {
        "raw_data_summary": "...",
        "table_summary": "...",
        "llm_summary": {...}
    }
}
```

### 5. 特别注意事项

#### 5.1 数据类型处理
- **numpy类型**: 需要转换为Python原生类型进行JSON序列化
- **pandas类型**: DataFrame需要转换为字典或列表
- **日期时间**: 需要转换为ISO格式字符串

#### 5.2 错误处理
- 所有模块都应该有完善的异常处理
- 错误信息应该包含足够的上下文
- 失败时应该保持数据一致性

#### 5.3 性能考虑
- 大数据集处理时考虑分块处理
- 避免在内存中保存过多数据
- 合理使用缓存机制

---

## 扩展开发指南

### 1. 添加新的数据源

#### 1.1 扩展数据加载器
```python
# 在 modules/data_loader.py 中添加
def load_database_data(self, connection_string: str, query: str) -> pd.DataFrame:
    """从数据库加载数据"""
    pass

def load_api_data(self, api_url: str, params: dict) -> pd.DataFrame:
    """从API加载数据"""
    pass
```

#### 1.2 添加新的文件格式支持
```python
# 在 modules/data_loader.py 中添加
def load_parquet_file(self, file_path: str) -> pd.DataFrame:
    """加载Parquet文件"""
    pass

def load_json_file(self, file_path: str) -> pd.DataFrame:
    """加载JSON文件"""
    pass
```

### 2. 添加新的分析模块

#### 2.1 创建新的分析模块
```python
# 创建 modules/time_series_analysis.py
class TimeSeriesAnalyzer:
    """时间序列分析模块"""
    
    def analyze_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """分析时间趋势"""
        pass
    
    def detect_seasonality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """检测季节性"""
        pass
```

#### 2.2 集成到主流程
```python
# 在 app.py 和 cli.py 中添加
from modules.time_series_analysis import TimeSeriesAnalyzer

# 在分析流程中添加
time_analyzer = TimeSeriesAnalyzer()
time_results = time_analyzer.analyze_trends(raw_df)
```

### 3. 添加新的输出格式

#### 3.1 创建新的输出器
```python
# 创建 modules/output_formatters.py
class ExcelFormatter:
    """Excel格式输出器"""
    
    def format_results(self, results: Dict[str, Any]) -> bytes:
        """格式化为Excel文件"""
        pass

class PDFFormatter:
    """PDF格式输出器"""
    
    def format_results(self, results: Dict[str, Any]) -> bytes:
        """格式化为PDF文件"""
        pass
```

#### 3.2 集成到CLI
```python
# 在 cli.py 中添加
@app.command()
def export(
    session_id: str,
    format: str = typer.Option("json", help="输出格式: json, excel, pdf"),
    output: str = typer.Option(None, help="输出文件路径")
):
    """导出分析结果"""
    pass
```

### 4. 添加新的可视化功能

#### 4.1 创建可视化模块
```python
# 创建 modules/visualizations.py
class DataVisualizer:
    """数据可视化模块"""
    
    def create_quality_chart(self, validation_results: Dict[str, Any]) -> str:
        """创建数据质量图表"""
        pass
    
    def create_statistics_chart(self, table_results: Dict[str, Any]) -> str:
        """创建统计图表"""
        pass
```

#### 4.2 集成到Web界面
```python
# 在 app.py 中添加
from modules.visualizations import DataVisualizer

# 在结果展示中添加
visualizer = DataVisualizer()
quality_chart = visualizer.create_quality_chart(validation_results)
st.plotly_chart(quality_chart)
```

---

## 使用说明

### 1. 基本使用流程

#### 1.1 命令行使用
```bash
# 1. 验证配置
python cli.py validate-config

# 2. 测试数据
python cli.py test-data --raw-data data.csv --table-data table.csv

# 3. 运行分析
python cli.py analyze --raw-data data.csv --table-data table.csv --verbose

# 4. 查看结果
python cli.py show-session <session_id>

# 5. 导出结果
python cli.py analyze --raw-data data.csv --table-data table.csv --output results.json
```

#### 1.2 Web界面使用
```bash
# 启动应用
python run_streamlit.py

# 访问界面
# http://localhost:8501
```

### 2. 配置管理

#### 2.1 修改配置
```bash
# 编辑配置文件
vim config/config.json

# 验证配置
python cli.py validate-config

# 重启应用（如果使用Web界面）
```

#### 2.2 使用自定义配置
```bash
# 创建自定义配置文件
cp config/config.json config/custom_config.json

# 使用自定义配置
python cli.py analyze --config config/custom_config.json --raw-data data.csv --table-data table.csv
```

### 3. 会话管理

#### 3.1 查看会话历史
```bash
# 列出所有会话
python cli.py list-sessions

# 查看特定会话
python cli.py show-session <session_id>

# 删除会话
python cli.py delete-session <session_id>
```

#### 3.2 会话数据位置
- **数据库文件**: `sessions.db` (SQLite)
- **日志文件**: `logs/app_YYYYMMDD.log`
- **临时文件**: 分析过程中的临时文件

### 4. 故障排除

#### 4.1 常见问题
```bash
# 依赖问题
pip install -r requirements.txt --force-reinstall

# 配置问题
python cli.py validate-config

# 数据格式问题
python cli.py test-data --raw-data data.csv --table-data table.csv

# 日志查看
tail -f logs/app_$(date +%Y%m%d).log
```

#### 4.2 调试模式
```bash
# 启用详细日志
python cli.py analyze --raw-data data.csv --table-data table.csv --verbose

# 查看调试信息
export LOG_LEVEL=DEBUG
python cli.py analyze --raw-data data.csv --table-data table.csv
```

### 5. 性能优化

#### 5.1 大数据集处理
```bash
# 使用分块处理
python cli.py analyze --raw-data large_data.csv --chunk-size 10000

# 使用并行处理
python cli.py analyze --raw-data data.csv --parallel --workers 4
```

#### 5.2 内存优化
```bash
# 限制内存使用
python cli.py analyze --raw-data data.csv --max-memory 2GB

# 使用流式处理
python cli.py analyze --raw-data data.csv --streaming
```

---

## 总结

### 项目特点
1. **模块化设计**: 每个功能模块独立，便于修改和扩展
2. **配置驱动**: 大部分参数通过配置文件管理
3. **完善的测试**: 每个模块都有对应的测试覆盖
4. **生产级特性**: 会话管理、日志系统、错误处理
5. **用户友好**: 多种使用方式，详细的文档

### 修改扩展要点
1. **规则修改**: 主要在配置文件和对应的规则引擎模块
2. **大模型集成**: 替换 `modules/llm_summarizer.py` 中的硬编码逻辑
3. **文本模板**: 在配置文件和模板定义处修改
4. **新功能**: 创建新模块并集成到主流程

### 使用建议
1. **开发环境**: 使用虚拟环境，定期更新依赖
2. **配置管理**: 使用版本控制管理配置文件
3. **测试验证**: 修改后及时运行测试
4. **日志监控**: 关注日志文件，及时发现问题
5. **性能监控**: 大数据集时注意内存和性能

这个项目为后续的功能扩展和优化提供了坚实的基础，具有良好的可维护性和可扩展性。 