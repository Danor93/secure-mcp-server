#!/usr/bin/env python3
"""
Startup script for the Secure MCP Server
"""
import sys
from pathlib import Path

# Add src directory to Python path
src_dir = Path(__file__).parent / "src"
sys.path.insert(0, str(src_dir))

from mcp_server.server import run_server
import asyncio

if __name__ == "__main__":
    print("Starting Secure MCP Server...")
    print("This server implements:")
    print("  - Resources: Secure file access with path validation")
    print("  - Tools: File operations with sanitization") 
    print("  - Prompts: Security-focused templates with injection prevention")
    print("\nSecurity features:")
    print("  - Input sanitization against injection attacks")
    print("  - Path traversal protection")
    print("  - File size limits")
    print("  - Extension whitelist")
    print("  - Safe directory restriction")
    print()
    
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        print("\nShutting down server...")
    except Exception as e:
        print(f"Server error: {e}")
        sys.exit(1)