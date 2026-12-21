@echo off
rem Kullanim: denetle.cmd metin.txt [--tur haber^|kose^|deneme^|akademik] [--dil tr^|en] [--json]
set "PY=C:\Users\furka\Music\InsanYaziImzasi\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -W ignore "%~dp0\04_denetle.py" %*
