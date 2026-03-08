"""Run this script inside Houdini's Python Shell to start the RPYC server.

Usage (in Houdini Python Shell):
    exec(open("/path/to/houdini-mcp/houdini_setup.py").read())

Or paste manually:
    import hrpyc
    hrpyc.start_server(port=18811)
"""

import hrpyc

port = 18811
hrpyc.start_server(port=port)
print(f"RPYC server started on port {port}")
print("Claude can now connect via the Houdini MCP server.")
