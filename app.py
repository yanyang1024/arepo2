"""
Streamlit主应用
整合所有模块功能，提供用户界面
"""

import streamlit as st
import pandas as pd
import os
from datetime import datetime
from typing import Dict, Any

# 导入项目模块
from modules.logger import log_manager
from modules.session_manager import session_manager
from modules.config_manager import config_manager
from modules.data_loader import data_loader
from modules.raw_data_rules import raw_data_rule_engine
from modules.table_rules import table_rule_engine
from modules.llm_summarizer import llm_summarizer


def main():
    """主应用函数"""
    st.set_page_config(
        page_title="数据分析和智能化总结系统",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("📊 数据分析和智能化总结系统")
    st.markdown("---")
    
    # 侧边栏
    with st.sidebar:
        st.header("系统设置")
        
        # 会话管理
        st.subheader("会话管理")
        if st.button("查看历史会话"):
            show_session_history()
        
        # 配置管理
        st.subheader("配置管理")
        if st.button("重新加载配置"):
            config_manager.reload_config()
            st.success("配置重新加载成功！")
        
        # 系统信息
        st.subheader("系统信息")
        st.info(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 日志级别
        log_level = st.selectbox(
            "日志级别",
            ["INFO", "DEBUG", "WARNING", "ERROR"],
            index=0
        )
    
    # 主界面
    tab1, tab2, tab3 = st.tabs(["📁 文件上传", "🔍 分析结果", "📈 历史记录"])
    
    with tab1:
        show_file_upload_tab()
    
    with tab2:
        show_analysis_results_tab()
    
    with tab3:
        show_history_tab()


def show_file_upload_tab():
    """显示文件上传标签页"""
    st.header("📁 文件上传")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("原始数据文件")
        raw_data_file = st.file_uploader(
            "选择原始数据文件 (CSV/Excel)",
            type=['csv', 'xlsx', 'xls'],
            key="raw_data"
        )
        
        if raw_data_file is not None:
            st.success(f"已上传: {raw_data_file.name}")
            
            # 显示文件信息
            try:
                df = pd.read_csv(raw_data_file) if raw_data_file.name.endswith('.csv') else pd.read_excel(raw_data_file)
                st.write(f"数据形状: {df.shape}")
                st.write("前5行数据:")
                st.dataframe(df.head())
            except Exception as e:
                st.error(f"文件读取失败: {str(e)}")
    
    with col2:
        st.subheader("统计表格文件")
        table_data_file = st.file_uploader(
            "选择统计表格文件 (CSV/Excel)",
            type=['csv', 'xlsx', 'xls'],
            key="table_data"
        )
        
        if table_data_file is not None:
            st.success(f"已上传: {table_data_file.name}")
            
            # 显示文件信息
            try:
                df = pd.read_csv(table_data_file) if table_data_file.name.endswith('.csv') else pd.read_excel(table_data_file)
                st.write(f"数据形状: {df.shape}")
                st.write("前5行数据:")
                st.dataframe(df.head())
            except Exception as e:
                st.error(f"文件读取失败: {str(e)}")
    
    # 分析按钮
    if st.button("🚀 开始分析", type="primary", use_container_width=True):
        if raw_data_file is not None and table_data_file is not None:
            run_analysis(raw_data_file, table_data_file)
        else:
            st.error("请先上传原始数据文件和统计表格文件！")


def show_analysis_results_tab():
    """显示分析结果标签页"""
    st.header("🔍 分析结果")
    
    # 从session_state获取结果
    if "analysis_results" in st.session_state:
        results = st.session_state.analysis_results
        
        # 显示会话信息
        if "session_id" in st.session_state:
            st.info(f"会话ID: {st.session_state.session_id}")
        
        # 显示各部分结果
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 原始数据分析")
            if "raw_data_summary" in results:
                st.write(results["raw_data_summary"])
            
            if "raw_data_validation" in results:
                with st.expander("原始数据验证详情"):
                    st.json(results["raw_data_validation"])
        
        with col2:
            st.subheader("📈 统计表格分析")
            if "table_summary" in results:
                st.write(results["table_summary"])
            
            if "table_validation" in results:
                with st.expander("统计表格验证详情"):
                    st.json(results["table_validation"])
        
        # 显示LLM总结
        st.subheader("🤖 综合分析报告")
        if "llm_summary" in results:
            st.markdown(results["llm_summary"])
        
        # 导出按钮
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📄 导出为Markdown"):
                export_to_markdown(results)
        with col2:
            if st.button("📊 导出为JSON"):
                export_to_json(results)
        with col3:
            if st.button("🔄 重新分析"):
                st.session_state.pop("analysis_results", None)
                st.rerun()
    
    else:
        st.info("请先上传文件并开始分析。")


def show_history_tab():
    """显示历史记录标签页"""
    st.header("📈 历史记录")
    
    # 获取历史会话
    sessions = session_manager.list_sessions(limit=20)
    
    if sessions:
        for session in sessions:
            with st.expander(f"会话 {session.session_id[:8]}... - {session.timestamp}"):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**状态:** {session.status}")
                    if session.input_files:
                        st.write("**输入文件:**")
                        for file_type, file_info in session.input_files.items():
                            st.write(f"  - {file_type}: {file_info}")
                
                with col2:
                    if session.final_results:
                        st.write("**结果:** 已完成")
                    else:
                        st.write("**结果:** 未完成")
                
                with col3:
                    if st.button(f"查看详情", key=f"view_{session.session_id}"):
                        show_session_details(session)
                    
                    if st.button(f"删除", key=f"delete_{session.session_id}"):
                        if session_manager.delete_session(session.session_id):
                            st.success("删除成功！")
                            st.rerun()
                        else:
                            st.error("删除失败！")
    else:
        st.info("暂无历史会话记录。")


def show_session_history():
    """显示会话历史"""
    st.header("📈 会话历史")
    sessions = session_manager.list_sessions(limit=10)
    
    if sessions:
        for session in sessions:
            st.write(f"- {session.session_id[:8]}... ({session.status}) - {session.timestamp}")
    else:
        st.info("暂无会话历史。")


def show_session_details(session):
    """显示会话详情"""
    st.header(f"会话详情: {session.session_id}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("基本信息")
        st.write(f"**会话ID:** {session.session_id}")
        st.write(f"**创建时间:** {session.timestamp}")
        st.write(f"**状态:** {session.status}")
        
        if session.error_message:
            st.error(f"**错误信息:** {session.error_message}")
    
    with col2:
        st.subheader("输入文件")
        if session.input_files:
            for file_type, file_info in session.input_files.items():
                st.write(f"**{file_type}:** {file_info}")
    
    if session.final_results:
        st.subheader("分析结果")
        st.json(session.final_results)


def run_analysis(raw_data_file, table_data_file):
    """运行分析流程"""
    try:
        with st.spinner("正在进行分析..."):
            # 保存文件到临时目录
            temp_dir = "temp"
            os.makedirs(temp_dir, exist_ok=True)
            
            raw_data_path = os.path.join(temp_dir, raw_data_file.name)
            table_data_path = os.path.join(temp_dir, table_data_file.name)
            
            with open(raw_data_path, "wb") as f:
                f.write(raw_data_file.getbuffer())
            
            with open(table_data_path, "wb") as f:
                f.write(table_data_file.getbuffer())
            
            # 创建会话
            input_files = {
                "raw_data": raw_data_file.name,
                "table_data": table_data_file.name
            }
            config_snapshot = config_manager.get_config_snapshot()
            
            session_id = session_manager.create_session(input_files, config_snapshot)
            st.session_state.session_id = session_id
            
            # 加载和验证数据
            raw_df, table_df, validation_results = data_loader.load_and_validate_files(
                raw_data_path, table_data_path
            )
            
            # 更新中间结果
            intermediate_results = {
                "validation_results": validation_results,
                "raw_data_shape": list(raw_df.shape),
                "table_data_shape": list(table_df.shape)
            }
            session_manager.update_intermediate_results(session_id, intermediate_results)
            
            # 原始数据规则评估
            raw_data_results = raw_data_rule_engine.evaluate_data_quality_rules(raw_df, session_id)
            raw_data_summary = raw_data_rule_engine.generate_raw_data_summary(raw_df, raw_data_results)
            
            # 统计表格规则评估
            table_results = table_rule_engine.evaluate_table_rules(table_df, session_id)
            table_summary = table_rule_engine.generate_table_summary(table_df, table_results)
            
            # LLM总结生成
            llm_result = llm_summarizer.generate_summary(raw_data_summary, table_summary, session_id)
            
            # 保存最终结果
            final_results = {
                "raw_data_summary": raw_data_summary,
                "table_summary": table_summary,
                "llm_summary": llm_result["summary"],
                "raw_data_validation": validation_results["raw_data"],
                "table_validation": validation_results["table_data"],
                "raw_data_rules": raw_data_results,
                "table_rules": table_results,
                "llm_result": llm_result
            }
            
            session_manager.update_final_results(session_id, final_results)
            
            # 保存到session_state
            st.session_state.analysis_results = final_results
            
            st.success("分析完成！")
            st.rerun()
    
    except Exception as e:
        st.error(f"分析失败: {str(e)}")
        if "session_id" in st.session_state:
            session_manager.mark_session_failed(st.session_state.session_id, str(e))


def export_to_markdown(results):
    """导出为Markdown格式"""
    try:
        markdown_content = f"""
# 数据分析报告

## 原始数据分析
{results.get('raw_data_summary', '无数据')}

## 统计表格分析
{results.get('table_summary', '无数据')}

## 综合分析报告
{results.get('llm_summary', '无数据')}

---
*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
        """.strip()
        
        st.download_button(
            label="📥 下载Markdown文件",
            data=markdown_content,
            file_name=f"analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown"
        )
    except Exception as e:
        st.error(f"导出失败: {str(e)}")


def export_to_json(results):
    """导出为JSON格式"""
    try:
        import json
        json_content = json.dumps(results, ensure_ascii=False, indent=2)
        
        st.download_button(
            label="📥 下载JSON文件",
            data=json_content,
            file_name=f"analysis_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    except Exception as e:
        st.error(f"导出失败: {str(e)}")


if __name__ == "__main__":
    main() 