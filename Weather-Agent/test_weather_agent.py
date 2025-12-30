"""Test script for the Weather Agent MCP server."""

import json
import subprocess
import sys

# Start the weather agent process
process = subprocess.Popen(
    [sys.executable, "weatheragent.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    bufsize=1
)

def send_request(request_dict):
    """Send a request to the MCP server and get the response."""
    request_json = json.dumps(request_dict)
    print(f"Sending: {request_json}")
    process.stdin.write(request_json + "\n")
    process.stdin.flush()
    
    response = process.stdout.readline()
    print(f"Received: {response}")
    return json.loads(response) if response else None

# Test 1: Initialize
print("\n=== Test 1: Initialize ===")
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {}
}
send_request(init_request)

# Test 2: List tools
print("\n=== Test 2: List Tools ===")
list_request = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}
send_request(list_request)

# Test 3: Call get_weather tool
print("\n=== Test 3: Get Weather for London ===")
call_request = {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
        "name": "get_weather",
        "arguments": {
            "location": "London"
        }
    }
}
send_request(call_request)

# Test 4: Get weather for another location
print("\n=== Test 4: Get Weather for New York ===")
call_request = {
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
        "name": "get_weather",
        "arguments": {
            "location": "New York"
        }
    }
}
send_request(call_request)

# Terminate the process
process.terminate()
process.wait()
print("\nServer stopped.")
