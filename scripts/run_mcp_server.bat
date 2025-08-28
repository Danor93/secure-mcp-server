@echo off
echo Starting MCP Server...
call mcp-server-env\Scripts\activate.bat
python start_server.py
pause