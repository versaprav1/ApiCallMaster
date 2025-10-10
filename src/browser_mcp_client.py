"""
Browser-Use MCP Client Adapter

@file purpose: Provides a Python client to communicate with browser-use MCP server
over stdio (JSON-RPC 2.0 protocol).

What this file does:
- Spawns/attaches browser-use MCP server process (local or Docker)
- Handles JSON-RPC communication over stdin/stdout
- Exposes browser automation tools as async methods
- Manages session lifecycle

How it fits into the system:
- Used by ApiCallMaster app.py to add browser automation capabilities
- Connects to browser-use MCP server running in Docker container
- Provides high-level interface for browser control
"""

import asyncio
import json
import uuid
from typing import Dict, Any, Optional, List
from enum import Enum
import subprocess
import sys


class MCPClientMode(Enum):
    """MCP client connection mode"""
    LOCAL = "local"  # Run uvx browser-use --mcp
    DOCKER = "docker"  # Run docker exec -i <container> browser-use --mcp


class BrowserUseMCPClient:
    """
    Client for browser-use MCP server (stdio transport).
    
    Usage:
        client = BrowserUseMCPClient(mode="docker", docker_container="browseruse-mcp")
        await client.initialize()
        result = await client.call_tool("browser_navigate", {"url": "https://example.com"})
        await client.close()
    """
    
    def __init__(
        self,
        mode: str = "docker",
        docker_container: str = "browseruse-mcp",
        local_command: Optional[List[str]] = None
    ):
        """
        Initialize MCP client.
        
        Args:
            mode: "local" or "docker"
            docker_container: Name of Docker container (for docker mode)
            local_command: Custom command for local mode (default: ["uvx", "browser-use", "--mcp"])
        """
        self.mode = MCPClientMode(mode.lower())
        self.docker_container = docker_container
        self.local_command = local_command or ["uvx", "browser-use", "--mcp"]
        
        self.process: Optional[subprocess.Popen] = None
        self.reader: Optional[asyncio.StreamReader] = None
        self.writer: Optional[asyncio.StreamWriter] = None
        self.request_id = 0
        self.pending_requests: Dict[str, asyncio.Future] = {}
        self.tools: List[Dict[str, Any]] = []
        self._read_task: Optional[asyncio.Task] = None
        
    async def initialize(self) -> Dict[str, Any]:
        """
        Start the MCP server process and initialize connection.
        
        Returns:
            Server capabilities and available tools
        """
        # Build command based on mode
        if self.mode == MCPClientMode.DOCKER:
            cmd = [
                "docker", "exec", "-i",
                self.docker_container,
                "browser-use", "--mcp"
            ]
        else:  # LOCAL
            cmd = self.local_command
        
        # Start process
        self.process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        # Create async streams
        loop = asyncio.get_event_loop()
        self.reader = asyncio.StreamReader(loop=loop)
        reader_protocol = asyncio.StreamReaderProtocol(self.reader)
        
        # Connect streams to process
        await loop.connect_read_pipe(lambda: reader_protocol, self.process.stdout)
        
        self.writer = asyncio.StreamWriter(
            self.process.stdin,
            reader_protocol,
            None,
            loop
        )
        
        # Start reading responses
        self._read_task = asyncio.create_task(self._read_responses())
        
        # Wait for initialization (MCP server may send initialization messages)
        await asyncio.sleep(1)
        
        # List available tools
        tools_result = await self.call_method("tools/list", {})
        if tools_result and "tools" in tools_result:
            self.tools = tools_result["tools"]
        
        return {
            "mode": self.mode.value,
            "tools_available": len(self.tools),
            "tools": [t.get("name") for t in self.tools]
        }
    
    async def _read_responses(self):
        """Background task to read responses from MCP server."""
        try:
            while True:
                line = await self.reader.readline()
                if not line:
                    break
                
                try:
                    response = json.loads(line.decode() if isinstance(line, bytes) else line)
                    
                    # Handle response
                    if "id" in response and response["id"] in self.pending_requests:
                        future = self.pending_requests.pop(response["id"])
                        if "error" in response:
                            future.set_exception(Exception(response["error"].get("message", "Unknown error")))
                        else:
                            future.set_result(response.get("result"))
                    
                except json.JSONDecodeError:
                    # Skip non-JSON lines (e.g., debug output)
                    continue
                except Exception as e:
                    print(f"Error processing response: {e}", file=sys.stderr)
        
        except Exception as e:
            print(f"Error in read loop: {e}", file=sys.stderr)
    
    async def call_method(self, method: str, params: Dict[str, Any]) -> Any:
        """
        Call a JSON-RPC method on the MCP server.
        
        Args:
            method: JSON-RPC method name
            params: Method parameters
            
        Returns:
            Method result
        """
        if not self.writer:
            raise RuntimeError("Client not initialized. Call initialize() first.")
        
        # Generate unique request ID
        self.request_id += 1
        request_id = str(self.request_id)
        
        # Build JSON-RPC request
        request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
            "params": params
        }
        
        # Create future for response
        future = asyncio.Future()
        self.pending_requests[request_id] = future
        
        # Send request
        request_line = json.dumps(request) + "\n"
        self.writer.write(request_line.encode())
        await self.writer.drain()
        
        # Wait for response (with timeout)
        try:
            result = await asyncio.wait_for(future, timeout=60.0)
            return result
        except asyncio.TimeoutError:
            self.pending_requests.pop(request_id, None)
            raise TimeoutError(f"Request {method} timed out after 60s")
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """
        Call a browser-use MCP tool.
        
        Args:
            tool_name: Name of the tool (e.g., "browser_navigate")
            arguments: Tool arguments
            
        Returns:
            Tool result
        """
        return await self.call_method("tools/call", {
            "name": tool_name,
            "arguments": arguments
        })
    
    # Convenience methods for common browser operations
    
    async def navigate(self, url: str) -> Dict[str, Any]:
        """Navigate to a URL."""
        return await self.call_tool("browser_navigate", {"url": url})
    
    async def get_state(self) -> Dict[str, Any]:
        """Get current page state (DOM + screenshot)."""
        return await self.call_tool("browser_get_state", {})
    
    async def click(self, selector: str) -> Dict[str, Any]:
        """Click an element."""
        return await self.call_tool("browser_click", {"selector": selector})
    
    async def type_text(self, selector: str, text: str) -> Dict[str, Any]:
        """Type text into an element."""
        return await self.call_tool("browser_type", {
            "selector": selector,
            "text": text
        })
    
    async def scroll(self, direction: str = "down", amount: int = 500) -> Dict[str, Any]:
        """Scroll the page."""
        return await self.call_tool("browser_scroll", {
            "direction": direction,
            "amount": amount
        })
    
    async def go_back(self) -> Dict[str, Any]:
        """Go back in browser history."""
        return await self.call_tool("browser_go_back", {})
    
    async def extract_content(self, selector: Optional[str] = None) -> Dict[str, Any]:
        """Extract content from the page."""
        params = {}
        if selector:
            params["selector"] = selector
        return await self.call_tool("browser_extract_content", params)
    
    async def list_tabs(self) -> List[Dict[str, Any]]:
        """List all open tabs."""
        result = await self.call_tool("browser_list_tabs", {})
        return result.get("tabs", [])
    
    async def switch_tab(self, tab_id: str) -> Dict[str, Any]:
        """Switch to a specific tab."""
        return await self.call_tool("browser_switch_tab", {"tab_id": tab_id})
    
    async def close_tab(self, tab_id: str) -> Dict[str, Any]:
        """Close a tab."""
        return await self.call_tool("browser_close_tab", {"tab_id": tab_id})
    
    async def list_sessions(self) -> List[Dict[str, Any]]:
        """List all browser sessions."""
        result = await self.call_tool("browser_list_sessions", {})
        return result.get("sessions", [])
    
    async def close_session(self, session_id: str) -> Dict[str, Any]:
        """Close a browser session."""
        return await self.call_tool("browser_close_session", {"session_id": session_id})
    
    async def close_all(self) -> Dict[str, Any]:
        """Close all browser sessions."""
        return await self.call_tool("browser_close_all", {})
    
    async def run_agent_task(self, task: str) -> Dict[str, Any]:
        """
        Delegate a complex task to the autonomous browser agent.
        
        This is useful for multi-step tasks that would be tedious to script manually.
        The agent will use its LLM to figure out the steps needed to complete the task.
        
        Args:
            task: Natural language description of the task
            
        Returns:
            Task result from the agent
        """
        return await self.call_tool("retry_with_browser_use_agent", {"task": task})
    
    async def close(self):
        """Close the MCP client and terminate the server process."""
        try:
            # Try to close all browser sessions gracefully
            await self.close_all()
        except:
            pass
        
        # Cancel read task
        if self._read_task:
            self._read_task.cancel()
            try:
                await self._read_task
            except asyncio.CancelledError:
                pass
        
        # Close writer
        if self.writer:
            self.writer.close()
            try:
                await self.writer.wait_closed()
            except:
                pass
        
        # Terminate process
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
    
    def __repr__(self):
        return f"BrowserUseMCPClient(mode={self.mode.value}, container={self.docker_container})"


# Example usage
async def example_usage():
    """Example of using the Browser-Use MCP client."""
    client = BrowserUseMCPClient(mode="docker", docker_container="browseruse-mcp")
    
    try:
        # Initialize
        print("Initializing MCP client...")
        init_result = await client.initialize()
        print(f"Connected! Tools available: {init_result['tools']}")
        
        # Navigate to a page
        print("\nNavigating to example.com...")
        await client.navigate("https://example.com")
        
        # Get page state
        print("\nGetting page state...")
        state = await client.get_state()
        print(f"Page title: {state.get('title', 'N/A')}")
        
        # Extract content
        print("\nExtracting heading...")
        content = await client.extract_content("h1")
        print(f"Heading content: {content}")
        
        # Use autonomous agent for complex task
        print("\nDelegating complex task to agent...")
        result = await client.run_agent_task(
            "Find the 'More information' link and tell me what it says"
        )
        print(f"Agent result: {result}")
        
    finally:
        print("\nClosing client...")
        await client.close()


if __name__ == "__main__":
    # Run example
    asyncio.run(example_usage())


