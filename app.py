import streamlit as st
import os
import uuid
from src.agent import OfficeAutomationAgent
from config import Config

def init_session_state():
    """初始化会话状态"""
    if "user_id" not in st.session_state:
        st.session_state.user_id = str(uuid.uuid4())
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "exec_logs" not in st.session_state:
        st.session_state.exec_logs = []

def main():
    """主函数，运行Streamlit应用"""
    st.set_page_config(
        page_title="多工具协同自动化办公Agent",
        page_icon="🤖",
        layout="wide"
    )
    
    init_session_state()
    Config.init_directories()
    
    if "agent" not in st.session_state:
        st.session_state.agent = OfficeAutomationAgent()
    
    st.title("🤖 多工具协同自动化办公Agent")
    st.markdown("基于LangChain的智能办公自动化平台")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        render_tool_panel()
        render_workflow_templates()
    
    with col1:
        render_chat_interface()
        render_execution_logs()

def render_tool_panel():
    """渲染工具面板"""
    st.sidebar.header("🔧 可用工具")
    
    tools_info = [
        {"name": "file_reader", "description": "读取文本文件、CSV、Excel内容", "icon": "📄", "enabled": True},
        {"name": "data_analyzer", "description": "数据汇总统计、相关性分析、筛选", "icon": "📊", "enabled": True},
        {"name": "web_scraper", "description": "抓取网页内容并提取信息", "icon": "🌐", "enabled": True},
        {"name": "report_generator", "description": "生成Markdown格式报告", "icon": "📝", "enabled": True},
        {"name": "calculator", "description": "数学计算工具", "icon": "🧮", "enabled": True}
    ]
    
    for tool in tools_info:
        with st.sidebar.expander(f"{tool['icon']} {tool['name']}", expanded=False):
            st.markdown(f"**描述：** {tool['description']}")
            st.markdown(f"**状态：** {'✅ 已启用' if tool['enabled'] else '❌ 已禁用'}")
    
    st.sidebar.divider()
    
    st.sidebar.header("📁 文件上传区")
    uploaded_file = st.sidebar.file_uploader(
        "上传数据文件",
        type=["csv", "xlsx", "txt"],
        help="上传后可以使用file_reader或data_analyzer工具处理"
    )
    
    if uploaded_file:
        file_path = os.path.join(Config.INPUT_DIR, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.sidebar.success(f"文件已保存：{uploaded_file.name}")
        st.sidebar.markdown(f"路径：{file_path}")

def render_workflow_templates():
    """渲染工作流模板"""
    st.sidebar.header("📋 快捷模板")
    
    templates = [
        {"name": "数据分析报告", "description": "读取CSV并生成分析报告", "prompt": "读取输入目录下的CSV文件，进行汇总统计分析，然后生成一份分析报告"},
        {"name": "网页内容整理", "description": "抓取网页并生成摘要", "prompt": "请提供一个网页URL，我来帮你抓取内容并整理成摘要"},
        {"name": "销售数据统计", "description": "分析销售数据", "prompt": "分析销售数据，计算总销售额、平均客单价、销售趋势"},
        {"name": "计算", "description": "数学计算", "prompt": "请提供一个数学表达式"}
    ]
    
    for template in templates:
        if st.sidebar.button(f"🚀 {template['name']}"):
            st.session_state.selected_template = template["prompt"]
            st.rerun()

def render_chat_interface():
    """渲染聊天界面"""
    for msg in st.session_state.chat_history:
        with st.chat_message("user"):
            st.markdown(msg["question"])
        with st.chat_message("assistant"):
            st.markdown(msg["answer"])
    
    user_input = st.chat_input("请描述您的办公需求...")
    
    if user_input:
        process_user_input(user_input)
    elif "selected_template" in st.session_state:
        process_user_input(st.session_state.selected_template)
        del st.session_state.selected_template

def process_user_input(user_input):
    """处理用户输入"""
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.spinner("正在分析需求并执行任务..."):
        result = st.session_state.agent.run(user_input)
        
        if result["success"]:
            with st.chat_message("assistant"):
                st.markdown(result["output"])
            
            st.session_state.chat_history.append({
                "question": user_input,
                "answer": result["output"]
            })
            
            if result.get("steps"):
                st.session_state.exec_logs.extend(result["steps"])
        else:
            with st.chat_message("assistant"):
                st.error(result["message"])

def render_execution_logs():
    """渲染执行日志"""
    if st.session_state.exec_logs:
        with st.expander("📜 任务执行日志", expanded=True):
            for i, log in enumerate(st.session_state.exec_logs[-10:], 1):
                st.markdown(f"**步骤 {i}:**")
                if log.get("tool"):
                    st.markdown(f"- 🛠️ 工具: `{log['tool']}`")
                if log.get("args"):
                    st.markdown(f"- 📋 参数: {log['args']}")
                if log.get("result"):
                    st.markdown(f"- 📊 结果: {log['result'][:200]}..." if len(str(log['result'])) > 200 else f"- 📊 结果: {log['result']}")
                st.markdown("---")
    
    if st.button("清空对话和日志"):
        st.session_state.chat_history = []
        st.session_state.exec_logs = []
        st.rerun()

if __name__ == "__main__":
    main()