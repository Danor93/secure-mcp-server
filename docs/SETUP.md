# MCP Server Setup Guide

## Quick Start

1. **Verify Python Installation**:
   ```bash
   py --version  # Should show Python 3.13.7
   ```

2. **Activate Virtual Environment**:
   ```bash
   source mcp-server-env/Scripts/activate
   ```

3. **Test the Server**:
   ```bash
   python test_server.py
   ```

4. **Start the MCP Server**:
   ```bash
   python start_server.py
   ```

## Claude Desktop Integration

### Step 1: Locate Claude Desktop Config File

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Linux**: `~/.config/Claude/claude_desktop_config.json`

### Step 2: Add MCP Server Configuration

Open your Claude Desktop config file and add this configuration:

```json
{
  "mcpServers": {
    "secure-mcp-demo": {
      "command": "python", 
      "args": [
        "-m",
        "src.mcp_server.server"
      ],
      "cwd": "C:\\Users\\danor\\Desktop\\RnD\\MCP-Server-Python",
      "env": {
        "PYTHONPATH": "C:\\Users\\danor\\Desktop\\RnD\\MCP-Server-Python\\src"
      }
    }
  }
}
```

**Important**: Update the `cwd` path to match your actual project location!

### Step 3: Restart Claude Desktop

Close and restart Claude Desktop to load the new MCP server.

## Testing the MCP Server

Once connected to Claude Desktop, you can test these features:

### Resources
- Ask Claude: "What resources are available?"
- Ask Claude: "Read the sample.txt file"
- Ask Claude: "Show me the config.json content"

### Tools  
- Ask Claude: "Write 'Hello MCP!' to a file called greeting.txt"
- Ask Claude: "Echo some text back to me"
- Ask Claude: "List all files in the safe directory"

### Prompts
- Ask Claude: "Use the secure_code_review prompt to analyze some Python code"
- Ask Claude: "Generate documentation using the safe_documentation prompt"

## Security Features Demonstrated

### Input Sanitization
The server will automatically:
- Block script injection attempts (`<script>`, `javascript:`)
- Prevent command injection (`eval()`, `exec()`)
- Sanitize HTML characters (`<`, `>`)

### Path Protection
- All file operations restricted to safe directory
- Path traversal attempts blocked (`../`, `..\\`)
- Only whitelisted file extensions allowed

### File Safety
- Maximum file size: 1MB
- Allowed extensions: .txt, .md, .json, .py, .js, .html, .css
- All content sanitized before storage

### Prompt Injection Prevention
- Dangerous patterns detected in prompt inputs
- Security-focused prompt templates
- Safe content generation guidelines

## Troubleshooting

### Server Won't Start
1. Check Python version: `py --version`
2. Ensure virtual environment is activated
3. Verify all dependencies installed: `pip list`

### Claude Desktop Connection Issues
1. Check config file syntax (valid JSON)
2. Verify file paths in configuration
3. Check Claude Desktop logs for errors
4. Restart Claude Desktop after config changes

### Permission Errors
1. Ensure write permissions in project directory
2. Check if antivirus is blocking file operations
3. Run from command prompt as administrator if needed

## Development Notes

- Server runs on stdio protocol (no network ports)
- All operations logged for security auditing
- Extensible design for adding new tools/prompts
- Production-ready security measures implemented

This implementation demonstrates all three MCP primitives with enterprise-level security considerations.