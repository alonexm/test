@echo off
echo 🚀 启动AI智能助手...
cd /d "%~dp0"
uv run streamlit run visual\app.py   
pause
