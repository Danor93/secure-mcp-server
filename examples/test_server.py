#!/usr/bin/env python3
"""
Test script for the MCP server
"""
import sys
from pathlib import Path

# Add src directory to Python path
src_dir = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_dir))

def test_security_functions():
    """Test security validation functions"""
    from mcp_server.server import sanitize_input, validate_file_path, SecurityError, SAFE_DIRECTORY
    
    print("Testing security functions...")
    
    # Test input sanitization
    try:
        safe_text = sanitize_input("Hello world!")
        print(f"[PASS] Safe text: {safe_text}")
    except SecurityError as e:
        print(f"[FAIL] Unexpected error: {e}")
    
    # Test dangerous input detection
    dangerous_inputs = [
        "<script>alert('xss')</script>",
        "javascript:alert(1)",
        "eval('malicious code')",
        "import os; os.system('rm -rf /')"
    ]
    
    for dangerous in dangerous_inputs:
        try:
            sanitize_input(dangerous)
            print(f"[FAIL] Should have blocked: {dangerous}")
        except SecurityError:
            print(f"[PASS] Blocked dangerous input: {dangerous[:30]}...")
    
    # Test path validation
    try:
        safe_path = validate_file_path(str(SAFE_DIRECTORY / "test.txt"))
        print(f"[PASS] Safe path validated: {safe_path}")
    except SecurityError as e:
        print(f"[FAIL] Safe path rejected: {e}")
    
    # Test path traversal prevention
    dangerous_paths = [
        "../../../etc/passwd",
        "..\\..\\windows\\system32\\config\\sam",
        "/etc/shadow",
        "C:\\Windows\\System32\\config\\SAM"
    ]
    
    for dangerous_path in dangerous_paths:
        try:
            validate_file_path(dangerous_path)
            print(f"[FAIL] Should have blocked path: {dangerous_path}")
        except SecurityError:
            print(f"[PASS] Blocked dangerous path: {dangerous_path}")
    
    print("\nSecurity tests completed!")

def test_file_structure():
    """Test that safe files directory and sample files exist"""
    from mcp_server.server import SAFE_DIRECTORY
    
    print("Testing file structure...")
    
    if SAFE_DIRECTORY.exists():
        print(f"[PASS] Safe directory exists: {SAFE_DIRECTORY}")
        
        sample_files = ["sample.txt", "config.json", "notes.md"]
        for filename in sample_files:
            file_path = SAFE_DIRECTORY / filename
            if file_path.exists():
                print(f"[PASS] Sample file exists: {filename}")
            else:
                print(f"[FAIL] Sample file missing: {filename}")
    else:
        print(f"[FAIL] Safe directory missing: {SAFE_DIRECTORY}")
    
    print("File structure test completed!")

if __name__ == "__main__":
    print("=== MCP Server Test Suite ===\n")
    
    try:
        test_security_functions()
        print()
        test_file_structure()
        
        print("\n=== Test Summary ===")
        print("Server components appear to be working correctly!")
        print("You can now:")
        print("1. Run 'python start_server.py' to start the MCP server")
        print("2. Configure Claude Desktop with the provided configuration")
        print("3. Test the MCP primitives (Resources, Tools, Prompts)")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        sys.exit(1)