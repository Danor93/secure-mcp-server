import asyncio
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence
import re
import os

import mcp.types as types
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
from pydantic import AnyUrl

# Security configuration
MAX_FILE_SIZE = 1024 * 1024  # 1MB limit
ALLOWED_EXTENSIONS = {'.txt', '.md', '.json', '.py', '.js', '.html', '.css'}
SAFE_DIRECTORY = Path(__file__).parent / "safe_files"

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SecurityError(Exception):
    """Raised when a security violation is detected"""
    pass

def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection attacks"""
    if not isinstance(text, str):
        raise SecurityError("Input must be a string")
    
    # Check for potential injection patterns
    dangerous_patterns = [
        r'<script[^>]*>',
        r'javascript:',
        r'vbscript:',
        r'data:text/html',
        r'eval\s*\(',
        r'exec\s*\(',
        r'import\s+os',
        r'__import__',
        r'file://',
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            logger.warning(f"Potential injection attempt blocked: {pattern}")
            raise SecurityError(f"Potentially dangerous content detected")
    
    # Remove or escape potentially dangerous characters
    sanitized = text.replace('<', '&lt;').replace('>', '&gt;')
    return sanitized

def validate_file_path(file_path: str) -> Path:
    """Validate and secure file paths"""
    try:
        path = Path(file_path).resolve()
        
        # Ensure path is within safe directory
        safe_dir = SAFE_DIRECTORY.resolve()
        if not str(path).startswith(str(safe_dir)):
            raise SecurityError("Path traversal attempt detected")
        
        # Check file extension
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            raise SecurityError(f"File type {path.suffix} not allowed")
        
        return path
    except Exception as e:
        raise SecurityError(f"Invalid file path: {e}")

def check_file_size(file_path: Path) -> None:
    """Check if file size is within limits"""
    if file_path.exists() and file_path.stat().st_size > MAX_FILE_SIZE:
        raise SecurityError(f"File size exceeds limit of {MAX_FILE_SIZE} bytes")

# Create safe directory if it doesn't exist
SAFE_DIRECTORY.mkdir(exist_ok=True)

# Create sample files for demonstration
sample_files = {
    "sample.txt": "This is a sample text file for MCP server demonstration.",
    "config.json": json.dumps({"app_name": "MCP Demo", "version": "1.0.0"}, indent=2),
    "notes.md": "# Sample Notes\n\nThis is a markdown file with some sample content.",
}

for filename, content in sample_files.items():
    sample_path = SAFE_DIRECTORY / filename
    if not sample_path.exists():
        sample_path.write_text(content)

server = Server("secure-mcp-demo")

@server.list_resources()
async def handle_list_resources() -> list[types.Resource]:
    """List available resources with security metadata"""
    resources = []
    
    try:
        for file_path in SAFE_DIRECTORY.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ALLOWED_EXTENSIONS:
                try:
                    check_file_size(file_path)
                    resources.append(
                        types.Resource(
                            uri=AnyUrl(f"file://{file_path.name}"),
                            name=file_path.name,
                            description=f"Secure file resource: {file_path.name}",
                            mimeType="text/plain" if file_path.suffix == ".txt" else "application/json"
                        )
                    )
                except SecurityError as e:
                    logger.warning(f"Skipping file {file_path}: {e}")
                    
    except Exception as e:
        logger.error(f"Error listing resources: {e}")
    
    return resources

@server.read_resource()
async def handle_read_resource(uri: AnyUrl) -> str:
    """Read resource content with security validation"""
    try:
        # Extract filename from URI
        filename = str(uri).replace("file://", "")
        file_path = validate_file_path(str(SAFE_DIRECTORY / filename))
        
        check_file_size(file_path)
        
        if not file_path.exists():
            raise SecurityError("File not found")
        
        content = file_path.read_text(encoding='utf-8')
        return sanitize_input(content)
        
    except SecurityError:
        raise
    except Exception as e:
        logger.error(f"Error reading resource: {e}")
        raise SecurityError(f"Failed to read resource: {e}")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List available tools with security descriptions"""
    return [
        types.Tool(
            name="safe_file_writer",
            description="Securely write content to files (restricted to safe directory)",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file (no paths, safe directory only)"
                    },
                    "content": {
                        "type": "string", 
                        "description": "Content to write (will be sanitized)"
                    }
                },
                "required": ["filename", "content"]
            },
        ),
        types.Tool(
            name="secure_echo",
            description="Echo text with security sanitization",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Text to echo back (will be sanitized)"
                    }
                },
                "required": ["text"]
            },
        ),
        types.Tool(
            name="list_safe_files",
            description="List files in the secure directory only",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent]:
    """Handle tool calls with security validation"""
    try:
        if name == "safe_file_writer":
            if not arguments or "filename" not in arguments or "content" not in arguments:
                raise SecurityError("Missing required arguments")
            
            filename = arguments["filename"]
            content = arguments["content"]
            
            # Validate filename (no paths allowed)
            if "/" in filename or "\\" in filename or ".." in filename:
                raise SecurityError("Path components not allowed in filename")
            
            file_path = validate_file_path(str(SAFE_DIRECTORY / filename))
            sanitized_content = sanitize_input(content)
            
            # Check content length
            if len(sanitized_content) > MAX_FILE_SIZE:
                raise SecurityError("Content too large")
            
            file_path.write_text(sanitized_content)
            
            return [types.TextContent(
                type="text", 
                text=f"Securely wrote {len(sanitized_content)} characters to {filename}"
            )]
        
        elif name == "secure_echo":
            if not arguments or "text" not in arguments:
                raise SecurityError("Missing text argument")
            
            sanitized_text = sanitize_input(arguments["text"])
            return [types.TextContent(type="text", text=f"Sanitized echo: {sanitized_text}")]
        
        elif name == "list_safe_files":
            files = []
            for file_path in SAFE_DIRECTORY.iterdir():
                if file_path.is_file():
                    files.append(f"{file_path.name} ({file_path.stat().st_size} bytes)")
            
            return [types.TextContent(
                type="text", 
                text=f"Safe directory contents:\n" + "\n".join(files)
            )]
        
        else:
            raise SecurityError(f"Unknown tool: {name}")
            
    except SecurityError:
        raise
    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        raise SecurityError(f"Tool execution failed: {e}")

@server.list_prompts()
async def handle_list_prompts() -> list[types.Prompt]:
    """List available prompts with security considerations"""
    return [
        types.Prompt(
            name="secure_code_review",
            description="Perform a security-focused code review with injection prevention",
            arguments=[
                types.PromptArgument(
                    name="code",
                    description="Code to review (will be sanitized)",
                    required=True,
                ),
                types.PromptArgument(
                    name="language", 
                    description="Programming language",
                    required=False,
                ),
            ],
        ),
        types.Prompt(
            name="safe_documentation",
            description="Generate safe documentation without exposing sensitive information",
            arguments=[
                types.PromptArgument(
                    name="topic",
                    description="Documentation topic (sanitized)",
                    required=True,
                ),
            ],
        ),
    ]

@server.get_prompt()
async def handle_get_prompt(name: str, arguments: dict[str, str] | None) -> types.GetPromptResult:
    """Handle prompt requests with security validation"""
    try:
        if name == "secure_code_review":
            if not arguments or "code" not in arguments:
                raise SecurityError("Code argument is required")
            
            code = sanitize_input(arguments["code"])
            language = sanitize_input(arguments.get("language", "unknown"))
            
            prompt_text = f"""
Please perform a security-focused code review on the following {language} code:

```{language}
{code}
```

Focus on:
1. Input validation and sanitization
2. Authentication and authorization 
3. Data exposure risks
4. Injection vulnerabilities
5. Error handling security

Provide specific recommendations for improvement.
"""
            
            return types.GetPromptResult(
                description=f"Security code review for {language} code",
                messages=[
                    types.PromptMessage(
                        role="user",
                        content=types.TextContent(type="text", text=prompt_text),
                    ),
                ],
            )
        
        elif name == "safe_documentation":
            if not arguments or "topic" not in arguments:
                raise SecurityError("Topic argument is required") 
            
            topic = sanitize_input(arguments["topic"])
            
            prompt_text = f"""
Create comprehensive documentation for: {topic}

Guidelines:
- Do not include sensitive information (passwords, keys, internal URLs)
- Focus on public API and user-facing features
- Include security best practices
- Use clear examples without real credentials
- Assume this documentation will be publicly available

Please generate professional, security-conscious documentation.
"""
            
            return types.GetPromptResult(
                description=f"Safe documentation for {topic}",
                messages=[
                    types.PromptMessage(
                        role="user", 
                        content=types.TextContent(type="text", text=prompt_text),
                    ),
                ],
            )
        
        else:
            raise SecurityError(f"Unknown prompt: {name}")
            
    except SecurityError:
        raise
    except Exception as e:
        logger.error(f"Prompt handling error: {e}")
        raise SecurityError(f"Prompt handling failed: {e}")

async def run_server():
    """Run the MCP server"""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        logger.info("Secure MCP Server starting...")
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="secure-mcp-demo",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(run_server())