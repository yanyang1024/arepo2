帮我完成一个项目的初版demo，这个项目主要是做数据分析和智能化总结。目前想先做一个初级版本demo，输入原始数据、和原始数据对应的表格。
场景：
1.输入原始数据 - 进行一些数据处理 有固有的一些阈值和计算进行判断数据是否符合某些标准 符合某些标准对应一些summary文段 不符合的对应一些文段
2.用原始数据制作的统计表格 - 准备进行一些统计分析 和进行一些固定标准的判断 符合某些标准对应一些summary文段 不符合的对应一些文段
3.用原始数据和表格进行大模型总结 - 进行一些不固定标准但有一些语言参照和项目背景参照作为上下文的大模型辅助总结

即 将标准分为框架内可量化衡量的标准（1 2）和框架外不可量化衡量的标准（3） 
   结论有固定的文段的形式（1 2）和不固定的文段但有相对固定格式的形式（3），同时对于3还有对应的上下文背景参考文段用于更好的辅助智能生成，注意- 这些文段要进行会话管理和状态管理 方便监督和后续修改

要求 ：
初版demo对于判断标准都不用写的过细， 后续再完善
初版需要注重会话管理和状态管理的功能 方便后续修改

可以参考的一些实现方式建议
```
初版 Demo 的代码模块（按“从输入到输出”的先后顺序划分）

1. 文件输入模块  
   功能：接受并识别用户上传的原始数据文件（CSV/JSON）和统计表格文件（CSV/Excel）。  
   技术建议：用 Streamlit 的 st.file_uploader；pandas 自动推断分隔符；openpyxl 处理 xlsx。  

2. 数据加载与校验模块  
   功能：把文件读成 DataFrame，做最基础的列名/缺失值校验，给出加载成功/失败的反馈。  
   技术建议：pandas.read_* 系列 + pandera 做轻量级 schema 检查。  

3. 会话与状态管理模块  
   功能：为每一次“运行”生成唯一的 session_id，把输入文件、配置快照、中间结果、最终文本都存进 SQLite；支持“回放/修改/再运行”。  
   技术建议：Streamlit st.session_state 保存当前会话；SQLite JSON 列保存结构化数据；key 为 session_id + timestamp。  

4. 固定规则引擎（原始数据版）  
   功能：读取 config.json 中的阈值和公式，对原始 DataFrame 做布尔/数值判断，返回“符合/不符合”对应的固定文段列表。  
   技术建议：把规则写成可热加载的 Python 函数表；用 functools.lru_cache 避免重复计算。  

5. 固定规则引擎（统计表格版）  
   功能：对统计表格 DataFrame 计算均值、CV、最大最小等统计量，再按 config.json 的表格阈值判断，生成固定文段。  
   技术建议：pandas.describe + 自定义聚合函数；同样热加载规则。  

6. LLM 总结模块  
   功能：把①原始数据+②统计表格的判定结果+③背景上下文 prompt 一并送入大模型，返回半固定格式的总结段落。  
   技术建议：LangChain ConversationChain 或纯 OpenAI chat.completions.create；把 prompt 模板放 prompts/ 目录，支持版本管理。  

7. 结果展示与交互模块  
   功能：前端一次性展示三段 summary；提供“重新编辑阈值→重新运行”按钮；支持把结果导出为 Markdown/PDF。  
   技术建议：Streamlit expander 折叠三段结果；st.download_button 导出；st.form 收集用户实时修改。  

8. 配置热加载模块  
   功能：把阈值、公式、prompt 模板全部外置到 JSON/YAML；程序运行时监听文件变化（watchdog）或按钮触发 reload。  
   技术建议：Pydantic Settings 解析配置；jsonschema 做运行时校验。  

9. 日志与调试模块（可选但强烈建议）  
   功能：记录每一步的输入、输出、耗时，方便后期调试和演示。  
   技术建议：loguru 做结构化日志；日志级别通过环境变量控制。  

10. CLI 与脚本入口模块  
    功能：除 Streamlit 外，提供一个最小 CLI（python run.py --config x.json --data a.csv --table b.csv），便于自动化测试。  
    技术建议：Typer 快速写 CLI；支持 --dry-run 只打印规则输出而不调 LLM。



FastAPI和一些Scalable API进行开发时可以对会话与状态管理：  
   • 依赖注入可以把 `SessionStore` 当成单例服务注入，采用天然内存支持或 SQLite 会话存储的方案。  
   • 支持 WebSocket，后期若把前端换成 React/Vue，也能复用同一套后端会话逻辑。  

##  项目完善总结

我已经为您详细完善了数据分析和智能化总结系统的修改、扩展和使用说明。以下是完整的总结：

### 📚 新增文档

1. **`DEVELOPMENT_GUIDE.md`** - 详细的开发指南
   - 规则修改指南（配置文件 + 代码逻辑）
   - 大模型集成指南（替换硬编码逻辑）
   - 文本模板修改指南（固定规则 + 灵活规则 + 大模型格式）
   - 模块输入输出规范（数据格式 + 结果格式）
   - 扩展开发指南（新数据源 + 新分析模块 + 新输出格式）
   - 使用说明（基本流程 + 配置管理 + 故障排除）

2. **`QUICK_REFERENCE.md`** - 快速参考卡片
   - 核心修改位置表格
   - 数据格式规范
   - 常用命令
   - 重要注意事项
   - 扩展开发模板
   - 调试技巧

###  关键修改位置总结

#### 1. 固定规则修改
- **配置文件**: `config/config.json` 中的 `data_processing` 和 `statistical_analysis` 部分
- **规则逻辑**: `modules/raw_data_rules.py` 和 `modules/table_rules.py` 中的 `_evaluate_*_rule()` 方法
- **文本生成**: 对应模块中的 `generate_*_summary()` 方法

#### 2. 大模型集成
- **主要文件**: `modules/llm_summarizer.py`
- **替换位置**: `generate_summary()` 方法中的硬编码逻辑
- **配置扩展**: `config/config.json` 中添加 `llm_config` 部分

#### 3. 文本模板修改
- **固定规则文本**: 在规则引擎模块的总结生成方法中
- **灵活规则文本**: `config/config.json` 中的 `llm_prompts` 部分
- **硬编码模板**: `modules/llm_summarizer.py` 中的模板定义

### 📋 数据格式规范

#### 原始数据格式
- **类型**: pandas.DataFrame
- **要求**: 建议包含数值列
- **示例**: 包含 id, name, value, category 等列

#### 统计表格格式
- **必需列**: category, count, mean_value, std_value, cv_value, min_value, max_value
- **数据类型**: category(str), 其他(numeric)

### ⚠️ 特别注意事项

#### 1. 数据类型处理
- **numpy类型**: 需要转换为Python原生类型进行JSON序列化
- **pandas类型**: DataFrame需要转换为字典或列表
- **日期时间**: 需要转换为ISO格式字符串

#### 2. 配置修改
- 修改后必须运行 `python cli.py validate-config` 验证
- 规则名称必须唯一
- 阈值设置要符合业务逻辑

#### 3. 测试验证
- 修改后运行对应测试: `python -m pytest tests/test_*.py`
- 确保所有58个测试通过
- 关注日志文件中的错误信息

###  扩展开发模板

#### 添加新规则
1. 在 `config/config.json` 中添加规则定义
2. 在对应的规则引擎中添加处理逻辑
3. 运行测试验证

#### 添加新模块
1. 创建新的模块文件
2. 在主流程中集成
3. 添加对应的测试

#### 添加新输出格式
1. 创建输出器类
2. 在CLI中集成新的导出命令

### 📊 项目文件结构

```
<code_block_to_apply_changes_from>
nandp/
├── modules/                 # 核心功能模块 (7个)
├── config/                 # 配置文件
├── data/                   # 示例数据
├── tests/                  # 测试文件 (6个测试模块)
├── logs/                   # 日志文件
├── app.py                  # Streamlit应用
├── cli.py                  # 命令行接口
├── run_streamlit.py        # 启动脚本
├── requirements.txt        # 依赖管理
├── README.md              # 项目说明
├── QUICKSTART.md          # 快速开始指南
├── PROJECT_SUMMARY.md     # 项目总结
├── DEVELOPMENT_GUIDE.md   # 详细开发指南
└── QUICK_REFERENCE.md     # 快速参考卡片
```

### 🎊 项目特点

1. **模块化设计**: 每个功能模块独立，便于修改和扩展
2. **配置驱动**: 大部分参数通过配置文件管理
3. **完善的测试**: 每个模块都有对应的测试覆盖
4. **生产级特性**: 会话管理、日志系统、错误处理
5. **用户友好**: 多种使用方式，详细的文档
6. **可扩展性**: 清晰的扩展开发模板和指南

这个项目现在具备了完整的开发指南和使用说明，为后续的功能扩展和优化提供了坚实的基础。无论是修改现有规则、集成大模型，还是添加新功能，都有详细的指导文档和代码模板可以参考。

