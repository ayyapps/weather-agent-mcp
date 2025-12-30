"""Minimal FastMCP implementation for the Weather Agent MCP server."""

import json
import sys
from typing import Callable, Dict, Any, Optional


class FastMCP:
    """A lightweight Model Context Protocol server implementation."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.tools: Dict[str, Dict[str, Any]] = {}
        self.tool_functions: Dict[str, Callable] = {}
    
    def tool(self, name: Optional[str] = None):
        """Decorator to register a tool."""
        def decorator(func: Callable) -> Callable:
            tool_name = name or func.__name__
            self.tools[tool_name] = {
                "name": tool_name,
                "description": func.__doc__ or "",
            }
            self.tool_functions[tool_name] = func
            return func
        return decorator
    
    def run(self, transport: str = "stdio"):
        """Run the MCP server with the specified transport."""
        if transport == "stdio":
            self._run_stdio()
        else:
            raise ValueError(f"Unsupported transport: {transport}")
    
    def _run_stdio(self):
        """Run the server using stdio transport (reads from stdin, writes to stdout)."""
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                
                request = json.loads(line)
                response = self._handle_request(request)
                if response:  # Only send response if there is one (not for notifications)
                    print(json.dumps(response))
                    sys.stdout.flush()
            except Exception as e:
                # Only send error response if this was a request (has id)
                error_response = {
                    "jsonrpc": "2.0",
                    "error": {
                        "code": -32603,
                        "message": f"Internal error: {str(e)}"
                    }
                }
                try:
                    request_data = json.loads(line) if line else {}
                    if "id" in request_data:
                        error_response["id"] = request_data["id"]
                        print(json.dumps(error_response))
                        sys.stdout.flush()
                except:
                    pass
    
    def _handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an incoming MCP request."""
        method = request.get("method", "")
        params = request.get("params", {})
        request_id = request.get("id")
        
        # Handle notifications (no id field) - don't send response
        if request_id is None and method.startswith("notifications/"):
            return None
        
        if method == "initialize":
            return self._handle_initialize(request_id)
        elif method == "tools/list":
            return self._handle_list_tools(request_id)
        elif method == "tools/call":
            return self._handle_call_tool(request_id, params)
        else:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }
    
    def _handle_initialize(self, request_id: Optional[int]) -> Dict[str, Any]:
        """Handle the initialize request."""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "serverInfo": {
                    "name": self.name,
                    "version": "1.0.0"
                }
            }
        }
    
    def _handle_list_tools(self, request_id: Optional[int]) -> Dict[str, Any]:
        """Handle the tools/list request."""
        tools = []
        for name, tool_info in self.tools.items():
            tools.append({
                "name": name,
                "description": tool_info["description"],
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "The location to get weather for"
                        }
                    },
                    "required": ["location"]
                }
            })
        
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": tools
            }
        }
    
    def _handle_call_tool(self, request_id: Optional[int], params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a tools/call request."""
        tool_name = params.get("name", "")
        tool_args = params.get("arguments", {})
        
        if tool_name not in self.tool_functions:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32602,
                    "message": f"Tool not found: {tool_name}"
                }
            }
        
        try:
            # Extract location from arguments
            location = tool_args.get("location", "")
            result = self.tool_functions[tool_name](location)
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": result
                        }
                    ]
                }
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32603,
                    "message": f"Tool execution error: {str(e)}"
                }
            }
