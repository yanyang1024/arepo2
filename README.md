# 数据分析和智能化总结项目

## 项目简介
这是一个数据分析和智能化总结的初版demo项目，主要功能包括：
- 原始数据处理和固定规则判断
- 统计表格分析和固定标准判断
- 大模型辅助总结（初版使用硬编码）

## 项目结构
```
nandp/
├── modules/           # 核心功能模块
├── config/           # 配置文件
├── data/             # 示例数据
├── logs/             # 日志文件
├── tests/            # 测试文件
├── requirements.txt  # 项目依赖
└── README.md        # 项目说明
```

## 安装和运行

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行Streamlit应用
```bash
streamlit run app.py
```

### 3. 运行CLI版本
```bash
python cli.py --help
```

## 开发说明
- 初版demo采用最简单的逻辑，注重功能跑通
- 大模型部分暂时使用硬编码，后续优化
- 重点实现会话管理、状态管理和日志调试功能 