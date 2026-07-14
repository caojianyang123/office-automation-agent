from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from src.agent import OfficeAutomationAgent
from config import Config
import os
import uuid

app = FastAPI(title="办公自动化助手", version="1.0.0")

Config.init_directories()

chat_sessions = {}

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    success: bool
    output: str
    steps: list = []

class UploadResponse(BaseModel):
    success: bool
    filename: str
    filepath: str

@app.get("/")
async def index():
    return FileResponse("static/index.html")

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        if request.user_id not in chat_sessions:
            chat_sessions[request.user_id] = OfficeAutomationAgent()
        
        agent = chat_sessions[request.user_id]
        result = agent.run(request.message)
        
        return ChatResponse(
            success=result["success"],
            output=result["output"],
            steps=result.get("steps", [])
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tools")
async def get_tools():
    tools = [
        {"name": "file_reader", "description": "读取文本文件、CSV、Excel内容", "icon": "📄"},
        {"name": "data_analyzer", "description": "数据汇总统计、相关性分析、筛选", "icon": "📊"},
        {"name": "web_scraper", "description": "抓取网页内容并提取信息", "icon": "🌐"},
        {"name": "report_generator", "description": "生成Markdown格式报告", "icon": "📝"},
        {"name": "calculator", "description": "数学计算工具", "icon": "🧮"}
    ]
    return {"tools": tools}

@app.post("/api/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    try:
        file_path = os.path.join(Config.INPUT_DIR, file.filename)
        with open(file_path, "wb") as f:
            f.write(await file.read())
        return UploadResponse(
            success=True,
            filename=file.filename,
            filepath=file_path
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "office-automation-agent"}

app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)