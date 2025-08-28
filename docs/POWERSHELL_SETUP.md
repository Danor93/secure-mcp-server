# PowerShell Setup for MCP Server

## Option 1: Use Batch Files (Recommended)

Double-click these files:
- `activate_env.bat` - Activates environment and opens command prompt
- `run_mcp_server.bat` - Directly runs the MCP server

## Option 2: PowerShell with Bypass

Open PowerShell as Administrator and run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate the environment:
```powershell
& "path\to\your\project\mcp-server-env\Scripts\Activate.ps1"
```

## Option 3: PowerShell Bypass (One-time)

```powershell
PowerShell -ExecutionPolicy Bypass -Command "& 'path\to\your\project\mcp-server-env\Scripts\Activate.ps1'; python --version"
```

## Option 4: Direct Python Path

Use the Python executable directly:
```cmd
path\to\your\project\mcp-server-env\Scripts\python.exe start_server.py
```

## Testing Commands

Once activated, test with:
```cmd
python --version
python test_server.py
python demo_security.py  
python start_server.py
```

## Claude Desktop Integration

After activation, the server path in your Claude config should be:
```json
{
  "mcpServers": {
    "secure-mcp-demo": {
      "command": "path\\to\\your\\project\\mcp-server-env\\Scripts\\python.exe",
      "args": ["-m", "src.mcp_server.server"],
      "cwd": "path\\to\\your\\project",
      "env": {
        "PYTHONPATH": "path\\to\\your\\project\\src"
      }
    }
  }
}
```

This uses the full path to the virtual environment's Python executable.