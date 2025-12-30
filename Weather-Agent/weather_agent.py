#!/usr/bin/env python3
"""Weather Agent MCP Server - entry point for Claude Desktop."""

import os
import sys

# Add the project directory to the path so we can import fastmcp
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)

# Now import and run the weather agent
from weatheragent import mcp

if __name__ == "__main__":
    mcp.run(transport="stdio")
