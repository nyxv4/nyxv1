@echo off
cd /d "%~dp0"
python minexe_safe_clone.py
if errorlevel 1 pause
