import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """配置类，管理系统配置"""
    
    LLM_API_KEY = os.environ.get("DASHSCOPE_API_KEY") or os.getenv("LLM_API_KEY")
    LLM_MODEL = os.getenv("LLM_MODEL", "qwen3.7-plus")
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    INPUT_DIR = os.path.join(BASE_DIR, "input")
    OUTPUT_DIR = os.path.join(BASE_DIR, "output")
    
    TOOL_FILE_READER_ENABLED = os.getenv("TOOL_FILE_READER_ENABLED", "true").lower() == "true"
    TOOL_DATA_ANALYZER_ENABLED = os.getenv("TOOL_DATA_ANALYZER_ENABLED", "true").lower() == "true"
    TOOL_WEB_SCRAPER_ENABLED = os.getenv("TOOL_WEB_SCRAPER_ENABLED", "true").lower() == "true"
    TOOL_REPORT_GENERATOR_ENABLED = os.getenv("TOOL_REPORT_GENERATOR_ENABLED", "true").lower() == "true"
    TOOL_CALCULATOR_ENABLED = os.getenv("TOOL_CALCULATOR_ENABLED", "true").lower() == "true"
    
    @classmethod
    def init_directories(cls):
        """初始化必要的目录"""
        os.makedirs(cls.INPUT_DIR, exist_ok=True)
        os.makedirs(cls.OUTPUT_DIR, exist_ok=True)
    
    @classmethod
    def validate(cls):
        """验证配置是否完整"""
        if not cls.LLM_API_KEY:
            raise ValueError("LLM_API_KEY 或 DASHSCOPE_API_KEY 未配置")
        return True