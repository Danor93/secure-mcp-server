# Claude Desktop Setup

## Configuration Steps

1. **Copy the template**:
   ```bash
   cp claude_desktop_config.template.json claude_desktop_config.json
   ```

2. **Edit `claude_desktop_config.json`**:
   - Replace `REPLACE_WITH_YOUR_PROJECT_PATH` with your actual project path
   - Example: `C:\\Users\\username\\path\\to\\secure-mcp-server`

3. **Locate your Claude Desktop config file**:
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
   - **Linux**: `~/.config/Claude/claude_desktop_config.json`

4. **Add the server configuration**:
   - If the file doesn't exist, create it with just the content from your `claude_desktop_config.json`
   - If it exists, add the `secure-mcp-demo` entry to the existing `mcpServers` object

5. **Restart Claude Desktop**

## Example Final Configuration

```json
{
  "mcpServers": {
    "secure-mcp-demo": {
      "command": "C:\\Users\\danor\\Desktop\\RnD\\secure-mcp-server\\mcp-server-env\\Scripts\\python.exe",
      "args": ["-m", "src.mcp_server.server"],
      "cwd": "C:\\Users\\danor\\Desktop\\RnD\\secure-mcp-server",
      "env": {
        "PYTHONPATH": "C:\\Users\\danor\\Desktop\\RnD\\secure-mcp-server\\src"
      }
    }
  }
}
```

## Testing

Once configured, you can test in Claude Desktop:
- "What resources are available?"
- "Write 'Hello MCP!' to a file called test.txt"
- "Use the secure_code_review prompt"