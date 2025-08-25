"""
CLI入口模块
提供命令行界面，支持自动化测试和批处理
"""

import typer
import os
import json
from pathlib import Path
from typing import Optional
from datetime import datetime

# 导入项目模块
from modules.logger import log_manager
from modules.session_manager import session_manager
from modules.config_manager import config_manager
from modules.data_loader import data_loader
from modules.raw_data_rules import raw_data_rule_engine
from modules.table_rules import table_rule_engine
from modules.llm_summarizer import llm_summarizer


app = typer.Typer(
    name="数据分析系统",
    help="数据分析和智能化总结系统 - 命令行版本",
    add_completion=False
)


@app.command()
def analyze(
    raw_data: str = typer.Option(..., "--raw-data", "-r", help="原始数据文件路径"),
    table_data: str = typer.Option(..., "--table-data", "-t", help="统计表格文件路径"),
    config_file: Optional[str] = typer.Option(None, "--config", "-c", help="配置文件路径"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="输出文件路径"),
    dry_run: bool = typer.Option(False, "--dry-run", help="仅运行规则评估，不生成LLM总结"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="详细输出")
):
    """
    分析数据文件并生成报告
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(raw_data):
            typer.echo(f"错误: 原始数据文件不存在: {raw_data}")
            raise typer.Exit(1)
        
        if not os.path.exists(table_data):
            typer.echo(f"错误: 统计表格文件不存在: {table_data}")
            raise typer.Exit(1)
        
        # 加载配置
        if config_file and os.path.exists(config_file):
            config_manager.config_path = Path(config_file)
            config_manager.load_config()
            if verbose:
                typer.echo(f"已加载配置文件: {config_file}")
        
        # 创建会话
        input_files = {
            "raw_data": raw_data,
            "table_data": table_data
        }
        config_snapshot = config_manager.get_config_snapshot()
        
        session_id = session_manager.create_session(input_files, config_snapshot)
        typer.echo(f"会话ID: {session_id}")
        
        # 加载和验证数据
        typer.echo("正在加载和验证数据...")
        raw_df, table_df, validation_results = data_loader.load_and_validate_files(
            raw_data, table_data
        )
        
        if verbose:
            typer.echo(f"原始数据形状: {raw_df.shape}")
            typer.echo(f"表格数据形状: {table_df.shape}")
        
        # 更新中间结果
        intermediate_results = {
            "validation_results": validation_results,
            "raw_data_shape": list(raw_df.shape),
            "table_data_shape": list(table_df.shape)
        }
        session_manager.update_intermediate_results(session_id, intermediate_results)
        
        # 原始数据规则评估
        typer.echo("正在评估原始数据规则...")
        raw_data_results = raw_data_rule_engine.evaluate_data_quality_rules(raw_df, session_id)
        raw_data_summary = raw_data_rule_engine.generate_raw_data_summary(raw_df, raw_data_results)
        
        if verbose:
            typer.echo(f"原始数据总结: {raw_data_summary}")
        
        # 统计表格规则评估
        typer.echo("正在评估统计表格规则...")
        table_results = table_rule_engine.evaluate_table_rules(table_df, session_id)
        table_summary = table_rule_engine.generate_table_summary(table_df, table_results)
        
        if verbose:
            typer.echo(f"表格数据总结: {table_summary}")
        
        # LLM总结生成（如果不是dry_run模式）
        llm_summary = "未生成LLM总结（dry-run模式）"
        llm_result = None
        
        if not dry_run:
            typer.echo("正在生成LLM总结...")
            llm_result = llm_summarizer.generate_summary(raw_data_summary, table_summary, session_id)
            llm_summary = llm_result["summary"]
        
        # 保存最终结果
        final_results = {
            "raw_data_summary": raw_data_summary,
            "table_summary": table_summary,
            "llm_summary": llm_summary,
            "raw_data_validation": validation_results["raw_data"],
            "table_validation": validation_results["table_data"],
            "raw_data_rules": raw_data_results,
            "table_rules": table_results,
            "llm_result": llm_result
        }
        
        session_manager.update_final_results(session_id, final_results)
        
        # 输出结果
        if output:
            # 保存到文件
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(final_results, f, ensure_ascii=False, indent=2, default=str)
            typer.echo(f"结果已保存到: {output}")
        else:
            # 输出到控制台
            typer.echo("\n" + "="*50)
            typer.echo("分析结果")
            typer.echo("="*50)
            typer.echo(f"\n原始数据分析:\n{raw_data_summary}")
            typer.echo(f"\n统计表格分析:\n{table_summary}")
            typer.echo(f"\n综合分析报告:\n{llm_summary}")
            typer.echo("\n" + "="*50)
        
        typer.echo("分析完成！")
        
    except Exception as e:
        typer.echo(f"分析失败: {str(e)}")
        if "session_id" in locals():
            session_manager.mark_session_failed(session_id, str(e))
        raise typer.Exit(1)


@app.command()
def list_sessions(
    limit: int = typer.Option(10, "--limit", "-l", help="显示会话数量限制")
):
    """
    列出历史会话
    """
    try:
        sessions = session_manager.list_sessions(limit=limit)
        
        if not sessions:
            typer.echo("暂无历史会话记录。")
            return
        
        typer.echo(f"最近 {len(sessions)} 个会话:")
        typer.echo("-" * 80)
        
        for i, session in enumerate(sessions, 1):
            typer.echo(f"{i}. 会话ID: {session.session_id}")
            typer.echo(f"   时间: {session.timestamp}")
            typer.echo(f"   状态: {session.status}")
            if session.input_files:
                typer.echo(f"   文件: {list(session.input_files.keys())}")
            typer.echo()
    
    except Exception as e:
        typer.echo(f"获取会话列表失败: {str(e)}")
        raise typer.Exit(1)


@app.command()
def show_session(
    session_id: str = typer.Argument(..., help="会话ID")
):
    """
    显示指定会话的详细信息
    """
    try:
        session = session_manager.get_session(session_id)
        
        if not session:
            typer.echo(f"会话不存在: {session_id}")
            raise typer.Exit(1)
        
        typer.echo(f"会话详情: {session_id}")
        typer.echo("=" * 50)
        typer.echo(f"创建时间: {session.timestamp}")
        typer.echo(f"状态: {session.status}")
        
        if session.error_message:
            typer.echo(f"错误信息: {session.error_message}")
        
        if session.input_files:
            typer.echo("\n输入文件:")
            for file_type, file_info in session.input_files.items():
                typer.echo(f"  {file_type}: {file_info}")
        
        if session.final_results:
            typer.echo("\n分析结果:")
            typer.echo(f"  原始数据总结: {session.final_results.get('raw_data_summary', '无')}")
            typer.echo(f"  表格数据总结: {session.final_results.get('table_summary', '无')}")
            typer.echo(f"  LLM总结: {session.final_results.get('llm_summary', '无')}")
    
    except Exception as e:
        typer.echo(f"获取会话详情失败: {str(e)}")
        raise typer.Exit(1)


@app.command()
def delete_session(
    session_id: str = typer.Argument(..., help="会话ID")
):
    """
    删除指定会话
    """
    try:
        if session_manager.delete_session(session_id):
            typer.echo(f"会话删除成功: {session_id}")
        else:
            typer.echo(f"会话删除失败: {session_id}")
            raise typer.Exit(1)
    
    except Exception as e:
        typer.echo(f"删除会话失败: {str(e)}")
        raise typer.Exit(1)


@app.command()
def validate_config(
    config_file: str = typer.Option("config/config.json", "--config", "-c", help="配置文件路径")
):
    """
    验证配置文件
    """
    try:
        if not os.path.exists(config_file):
            typer.echo(f"配置文件不存在: {config_file}")
            raise typer.Exit(1)
        
        config_manager.config_path = Path(config_file)
        if config_manager.load_config():
            if config_manager.validate_config():
                typer.echo("配置文件验证通过！")
            else:
                typer.echo("配置文件验证失败！")
                raise typer.Exit(1)
        else:
            typer.echo("配置文件加载失败！")
            raise typer.Exit(1)
    
    except Exception as e:
        typer.echo(f"配置文件验证失败: {str(e)}")
        raise typer.Exit(1)


@app.command()
def test_data(
    raw_data: str = typer.Option(..., "--raw-data", "-r", help="原始数据文件路径"),
    table_data: str = typer.Option(..., "--table-data", "-t", help="统计表格文件路径")
):
    """
    测试数据文件加载和验证
    """
    try:
        typer.echo("正在测试数据文件...")
        
        # 测试原始数据文件
        typer.echo(f"测试原始数据文件: {raw_data}")
        raw_df = data_loader.load_file(raw_data)
        raw_validation = data_loader.validate_raw_data(raw_df)
        typer.echo(f"  形状: {raw_df.shape}")
        typer.echo(f"  验证结果: {'通过' if raw_validation['is_valid'] else '失败'}")
        if raw_validation['issues']:
            typer.echo(f"  问题: {raw_validation['issues']}")
        
        # 测试表格数据文件
        typer.echo(f"测试表格数据文件: {table_data}")
        table_df = data_loader.load_file(table_data)
        table_validation = data_loader.validate_table_data(table_df)
        typer.echo(f"  形状: {table_df.shape}")
        typer.echo(f"  验证结果: {'通过' if table_validation['is_valid'] else '失败'}")
        if table_validation['issues']:
            typer.echo(f"  问题: {table_validation['issues']}")
        
        typer.echo("数据文件测试完成！")
    
    except Exception as e:
        typer.echo(f"数据文件测试失败: {str(e)}")
        raise typer.Exit(1)


if __name__ == "__main__":
    app() 