@echo off
REM Thin wrapper — delegates to the cross-platform Python installer.
python "%~dp0install.py" %*
