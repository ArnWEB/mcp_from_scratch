import subprocess
import json
import time
import sys

def main():
    print("Starting mcp_02.py Server subprocess...")
    # Launch mcp_02.py as a subprocess
    process = subprocess.Popen(
        [sys.executable, "mcp_02.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    def send_message(msg):
        msg_str = json.dumps(msg)
        print(f"\n>>> CLIENT SENDING:\n{json.dumps(msg, indent=2)}")
        process.stdin.write(msg_str + "\n")
        process.stdin.flush()
        
        # Small delay to let the subprocess process the input
        time.sleep(0.1)
        
        # Read stdout line
        line = process.stdout.readline().strip()
        if line:
            response = json.loads(line)
            print(f"\n<<< SERVER RESPONDED:\n{json.dumps(response, indent=2)}")
        else:
            print("\n<<< SERVER SENT NO STDOUT")

    # 1. Send initialization request
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {
                "name": "SimulatedClient",
                "version": "1.0.0"
            }
        }
    }
    send_message(init_request)
    
    # 2. Send initialized notification (expects no response)
    initialized_notification = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }
    msg_str = json.dumps(initialized_notification)
    print(f"\n>>> CLIENT SENDING NOTIFICATION:\n{json.dumps(initialized_notification, indent=2)}")
    process.stdin.write(msg_str + "\n")
    process.stdin.flush()
    time.sleep(0.1)
    
    # 3. List tools
    list_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    send_message(list_request)
    
    # 4. Call tool
    call_request = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "calculate_factorial",
            "arguments": {
                "n": 5
            }
        }
    }
    send_message(call_request)
    
    # 5. Clean up subprocess
    print("\nTerminating server...")
    process.terminate()
    process.wait()
    
    # Print remaining stderr output
    stderr_content = process.stderr.read()
    if stderr_content:
        print("\n--- SERVER LOGS (STDERR):")
        print(stderr_content)

if __name__ == "__main__":
    main()
