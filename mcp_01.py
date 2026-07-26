import sys
import json

def log(message):
    """Safely log messages to stderr so they don't corrupt the stdout stream."""
    sys.stderr.write(f"LOG: {message}\n")
    sys.stderr.flush()

def send_response(response_obj):
    """Send a JSON-RPC response back to the client over stdout."""
    # Convert object to JSON, ensure it is a single line, and add a newline
    response_str = json.dumps(response_obj)
    sys.stdout.write(response_str + "\n")
    sys.stdout.flush()

def main():
    log("Server started. Listening for messages...")
    
    # Read stdin line-by-line. Each line is one JSON message from the client.
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
            
        try:
            # Parse the incoming JSON-RPC message
            request = json.loads(line)
        except json.JSONDecodeError:
            log("Received invalid JSON!")
            continue
            
        request_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})
        
        log(f"Received request: method='{method}', id={request_id}")

if __name__ == "__main__":
    main()