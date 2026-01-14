@echo off
cd /d "c:\Users\Lenovo\OneDrive\Dokumen\linear-regression-web-app-main"
call .venv\Scripts\activate.bat
python -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload
pause
