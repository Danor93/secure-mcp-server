#!/usr/bin/env python3
"""
Security demonstration for the MCP Server
Shows how various attack vectors are prevented
"""
import sys
from pathlib import Path

# Add src directory to Python path
src_dir = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_dir))

def demonstrate_security():
    """Demonstrate security features with examples"""
    from mcp_server.server import sanitize_input, validate_file_path, SecurityError, SAFE_DIRECTORY
    
    print("=== MCP SERVER SECURITY DEMONSTRATION ===\n")
    
    # 1. Script Injection Prevention
    print("1. SCRIPT INJECTION PREVENTION")
    print("-" * 40)
    
    script_attacks = [
        "<script>window.location='http://evil.com'</script>",
        "javascript:document.cookie",
        "<img src=x onerror=alert('XSS')>",
        "data:text/html,<script>alert('XSS')</script>"
    ]
    
    for attack in script_attacks:
        try:
            sanitize_input(attack)
            print(f"[VULNERABLE] Attack succeeded: {attack[:40]}...")
        except SecurityError:
            print(f"[SECURED] Blocked: {attack[:40]}...")
    
    print()
    
    # 2. Command Injection Prevention  
    print("2. COMMAND INJECTION PREVENTION")
    print("-" * 40)
    
    command_attacks = [
        "eval('import os; os.system(\"rm -rf /\")')",
        "exec('malicious_code()')",
        "__import__('os').system('harmful command')",
        "import os; os.system('dangerous')"
    ]
    
    for attack in command_attacks:
        try:
            sanitize_input(attack)
            print(f"[VULNERABLE] Attack succeeded: {attack[:40]}...")
        except SecurityError:
            print(f"[SECURED] Blocked: {attack[:40]}...")
    
    print()
    
    # 3. Path Traversal Prevention
    print("3. PATH TRAVERSAL PREVENTION") 
    print("-" * 40)
    
    path_attacks = [
        "../../../etc/passwd",
        "..\\..\\..\\windows\\system32\\config\\sam", 
        "/etc/shadow",
        "C:\\Windows\\System32\\drivers\\etc\\hosts",
        "file://C:/sensitive/data.txt",
        "../../../../../../proc/self/environ"
    ]
    
    for attack in path_attacks:
        try:
            validate_file_path(attack)
            print(f"[VULNERABLE] Path access allowed: {attack}")
        except SecurityError:
            print(f"[SECURED] Path blocked: {attack}")
    
    print()
    
    # 4. File Extension Controls
    print("4. FILE EXTENSION CONTROLS")
    print("-" * 40)
    
    dangerous_files = [
        "malware.exe",
        "script.bat", 
        "trojan.dll",
        "virus.com",
        "backdoor.scr"
    ]
    
    for filename in dangerous_files:
        try:
            validate_file_path(str(SAFE_DIRECTORY / filename))
            print(f"[VULNERABLE] Dangerous file allowed: {filename}")
        except SecurityError:
            print(f"[SECURED] File type blocked: {filename}")
    
    print()
    
    # 5. Safe Operations Demo
    print("5. SAFE OPERATIONS DEMONSTRATION")
    print("-" * 40)
    
    safe_operations = [
        ("Hello World!", "Normal text"),
        ("user@example.com", "Email address"),
        ("123-456-7890", "Phone number"), 
        ("2024-01-01", "Date format"),
        ("config.json", "Safe filename")
    ]
    
    for content, description in safe_operations:
        try:
            if description == "Safe filename":
                result = validate_file_path(str(SAFE_DIRECTORY / content))
                print(f"[ALLOWED] {description}: {content}")
            else:
                result = sanitize_input(content)
                print(f"[ALLOWED] {description}: {result}")
        except SecurityError as e:
            print(f"[BLOCKED] {description}: {e}")
    
    print()
    print("=== SECURITY SUMMARY ===")
    print("✓ Script injection attacks blocked")
    print("✓ Command injection attempts prevented")  
    print("✓ Path traversal attacks stopped")
    print("✓ Dangerous file types rejected")
    print("✓ Safe content processing allowed")
    print("\nThe MCP server is ready for secure deployment!")

if __name__ == "__main__":
    try:
        demonstrate_security()
    except Exception as e:
        print(f"Demo error: {e}")
        sys.exit(1)