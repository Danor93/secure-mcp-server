@echo off
echo Activating MCP Server virtual environment...
call mcp-server-env\Scripts\activate.bat
echo.
echo Virtual environment activated!
echo Python version:
python --version
echo.
echo You can now run:
echo   python start_server.py
echo   python test_server.py
echo   python demo_security.py
echo.
cmd /k