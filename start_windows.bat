@echo off
chcp 65001 > nul
cd /d %~dp0
echo Starting TikTok Sales Manager...
python main.py
pause
