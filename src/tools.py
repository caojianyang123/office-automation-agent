import os
import pandas as pd
import requests
from bs4 import BeautifulSoup
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Optional, Any, Type
from config import Config

Config.init_directories()

class FileReaderInput(BaseModel):
    file_path: str = Field(description="文件路径")

class FileReaderTool(BaseTool):
    """读取文件内容工具"""
    name: str = "file_reader"
    description: str = "读取文本文件、CSV、Excel内容，支持txt、csv、xlsx格式"
    args_schema: Type[BaseModel] = FileReaderInput
    
    def _run(self, file_path: str) -> str:
        if not os.path.isabs(file_path):
            file_path = os.path.join(Config.INPUT_DIR, file_path)
        
        if not os.path.exists(file_path):
            return f"文件不存在: {file_path}"
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == ".csv":
            df = pd.read_csv(file_path)
            return df.to_string()
        elif file_ext == ".xlsx":
            df = pd.read_excel(file_path)
            return df.to_string()
        elif file_ext == ".txt":
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            return f"不支持的文件格式: {file_ext}"

class DataAnalyzerInput(BaseModel):
    file_path: str = Field(description="CSV或Excel文件路径")
    analysis_type: str = Field(description="分析类型：summary(汇总统计)、correlation(相关性分析)、filter(筛选)")

class DataAnalyzerTool(BaseTool):
    """数据分析工具"""
    name: str = "data_analyzer"
    description: str = "对CSV或Excel数据进行分析，支持汇总统计、相关性分析、筛选"
    args_schema: Type[BaseModel] = DataAnalyzerInput
    
    def _run(self, file_path: str, analysis_type: str) -> str:
        try:
            if not os.path.isabs(file_path):
                file_path = os.path.join(Config.INPUT_DIR, file_path)
            
            if not os.path.exists(file_path):
                return f"文件不存在: {file_path}"
            
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext == ".csv":
                df = pd.read_csv(file_path)
            elif file_ext == ".xlsx":
                df = pd.read_excel(file_path)
            else:
                return f"不支持的文件格式: {file_ext}"
            
            if analysis_type == "summary":
                return df.describe().to_string()
            elif analysis_type == "correlation":
                return df.corr().to_string()
            elif analysis_type == "filter":
                return f"数据行数: {len(df)}\n列名: {list(df.columns)}\n前5行:\n{df.head().to_string()}"
            else:
                return f"不支持的分析类型: {analysis_type}"
        except Exception as e:
            return f"分析失败: {str(e)}"

class WebScraperInput(BaseModel):
    url: str = Field(description="网页URL")

class WebScraperTool(BaseTool):
    """网页内容抓取工具"""
    name: str = "web_scraper"
    description: str = "抓取网页内容并提取文本信息"
    args_schema: Type[BaseModel] = WebScraperInput
    
    def _run(self, url: str) -> str:
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            title = soup.title.string if soup.title else ""
            paragraphs = [p.get_text(strip=True) for p in soup.find_all("p")]
            
            return f"标题: {title}\n\n内容:\n" + "\n\n".join(paragraphs[:10])
        except Exception as e:
            return f"抓取失败: {str(e)}"

class ReportGeneratorInput(BaseModel):
    content: str = Field(description="报告内容")
    filename: str = Field(description="输出文件名，不含扩展名")

class ReportGeneratorTool(BaseTool):
    """报告生成工具"""
    name: str = "report_generator"
    description: str = "将内容写入Markdown文件，保存到输出目录"
    args_schema: Type[BaseModel] = ReportGeneratorInput
    
    def _run(self, content: str, filename: str) -> str:
        try:
            output_path = os.path.join(Config.OUTPUT_DIR, f"{filename}.md")
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"报告已生成: {output_path}"
        except Exception as e:
            return f"生成失败: {str(e)}"

class CalculatorInput(BaseModel):
    expression: str = Field(description="数学表达式，如: 2 + 3 * 4")

class CalculatorTool(BaseTool):
    """计算器工具"""
    name: str = "calculator"
    description: str = "计算数学表达式，支持加减乘除和括号"
    args_schema: Type[BaseModel] = CalculatorInput
    
    def _run(self, expression: str) -> str:
        try:
            expression = expression.replace(" ", "")
            if not expression.replace(".", "").replace("+", "").replace("-", "").replace("*", "").replace("/", "").replace("(", "").replace(")", "").isdigit():
                return "表达式包含非法字符"
            
            result = eval(expression)
            return f"{expression} = {result}"
        except Exception as e:
            return f"计算失败: {str(e)}"

def get_tools():
    """获取所有注册的工具"""
    tools = []
    
    if Config.TOOL_FILE_READER_ENABLED:
        tools.append(FileReaderTool())
    if Config.TOOL_DATA_ANALYZER_ENABLED:
        tools.append(DataAnalyzerTool())
    if Config.TOOL_WEB_SCRAPER_ENABLED:
        tools.append(WebScraperTool())
    if Config.TOOL_REPORT_GENERATOR_ENABLED:
        tools.append(ReportGeneratorTool())
    if Config.TOOL_CALCULATOR_ENABLED:
        tools.append(CalculatorTool())
    
    return tools