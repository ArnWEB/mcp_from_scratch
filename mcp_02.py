from typing import Any
import sys
import json
from enum import Enum

def log(message):
    """Safely log messages to stderr so they don't corrupt the stdout stream."""
    sys.stderr.write(f"LOG: {message}\n")
    sys.stderr.flush()

class McpMethods(Enum):
    INITIALIZE = "initialize"
    TOOLS_LIST = "tools/list"
    TOOLS_CALL = "tools/call"
    INITIALIZED = "notifications/initialized"

def initialize(request_id: int, params: Any):
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "protocolVersion": "2025-03-26",
            "capabilities": {
                "tools": {} # We declare that we support tools
            },
            "serverInfo": {
                "name": "from-scratch-mcp",
                "version": "1.0.0"
            }
        }
    }

def handle_tools_list(request_id: int):
    """List available tools."""
    tools = [
        {
            "name": "calculate_factorial",
            "description": "Calculate the factorial of a given integer.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "n": {
                        "type": "integer",
                        "description": "The number to calculate factorial for (must be non-negative)."
                    }
                },
                "required": ["n"]
            }
        }
    ]
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "tools": tools
        }
    }

def handle_tools_call(request_id: int, params: Any):
    tool_name = params.get("name")
    arguments = params.get("arguments", {})
    
    if tool_name == "calculate_factorial":
        try:
            n = int(arguments.get("n", 0))
            if n < 0:
                raise ValueError("n must be non-negative")
            
            # Compute factorial
            result = 1
            for i in range(1, n + 1):
                result *= i
                
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": f"The factorial of {n} is {result}."
                        }
                    ],
                    "isError": False
                }
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": f"Error calculating factorial: {str(e)}"
                        }
                    ],
                    "isError": True
                }
            }
    else:
        # Return JSON-RPC error for method not found / tool not found
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": -32601,
                "message": f"Tool '{tool_name}' not found"
            }
        }

def handle_notify(request_id: int, params: Any):
    log("Handshake completed successfully!")

def send_response(response_obj):
    """Send a JSON-RPC response back to the client over stdout."""
    response_str = json.dumps(response_obj)
    sys.stdout.write(response_str + "\n")
    sys.stdout.flush()

def main():
    log("Server started. Listening for messages...")
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
            
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            log("Received invalid JSON!")
            continue
            
        request_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})
        
        log(f"Received request: method='{method}', id={request_id}")

        if method == McpMethods.INITIALIZE.value:
            response = initialize(request_id, params)
            send_response(response)
        elif method == McpMethods.TOOLS_LIST.value:
            response = handle_tools_list(request_id)
            send_response(response)
        elif method == McpMethods.TOOLS_CALL.value:
            response = handle_tools_call(request_id, params)
            send_response(response)
        elif method == McpMethods.INITIALIZED.value:
            handle_notify(request_id, params)

if __name__ == "__main__":
    main()