# Browser-Use MCP Setup Checklist

**Copy this checklist and mark items as you complete them.**

## Prerequisites
- [ ] Docker Desktop installed and running
- [ ] Python 3.11+ installed
- [ ] At least one LLM API key (OpenAI, Anthropic, or OpenRouter)
- [ ] ApiCallMaster project cloned and working

## Step 1: Create Environment File
- [ ] Navigate to `browser-use/docker-praveen/` directory
- [ ] Create or edit `.env` file
- [ ] Add at least one API key:
  ```bash
  OPENAI_API_KEY=sk-...
  # OR
  ANTHROPIC_API_KEY=sk-ant-...
  # OR
  OPENROUTER_API_KEY=sk-or-...
  ```
- [ ] (Optional) Add browser settings:
  ```bash
  BROWSER_USE_HEADLESS=false
  BROWSER_USE_DISABLE_SECURITY=true
  ```
- [ ] Save and verify file exists

## Step 2: Build Docker Image (First Time Only)
- [ ] Open PowerShell in `browser-use` directory
- [ ] Run: `docker build -t browseruse .`
- [ ] Wait for build to complete (may take 5-10 minutes)
- [ ] Verify image exists: `docker images | Select-String browseruse`

**Alternative - Fast Build:**
- [ ] Run: `./docker/build-base-images.sh` (requires Git Bash/WSL)
- [ ] Run: `docker build -f Dockerfile.fast -t browseruse .`

## Step 3: Start Idle Container
- [ ] Navigate to project root (ApiCallMaster directory)
- [ ] Run: `.\scripts\maintenance\start_browser_mcp_container.ps1`
- [ ] Wait for success message: "🎉 Browser-Use MCP Container is Ready!"

**Manual Alternative:**
```powershell
$envFile = (Resolve-Path .\browser-use\docker-praveen\.env).Path
$dataDir = (Resolve-Path .\browser-use\data).Path

docker run -d `
  --name browseruse-mcp `
  --shm-size=2g `
  --user root `
  -v "$($dataDir):/data" `
  --env-file "$envFile" `
  browseruse `
  tail -f /dev/null
```

## Step 4: Verify Container
- [ ] Check container is running: `docker ps | Select-String browseruse-mcp`
- [ ] Should show: `browseruse-mcp ... Up ... `
- [ ] Check logs for errors: `docker logs browseruse-mcp`
- [ ] No errors should appear

## Step 5: Test Connection
- [ ] From project root, run: `python scripts/examples/test_browser_mcp.py`
- [ ] Should see:
  ```
  ✅ Connected! Available tools: 15
  ✅ Navigation complete
  ✅ Page title: Example Domain
  ✅ All basic operations completed successfully!
  ```
- [ ] If errors, check troubleshooting section below

## Step 6: Test Streamlit Integration
- [ ] Start Streamlit: `streamlit run app.py`
- [ ] Navigate to "🌐 Browser Automation" page
- [ ] Click "Connect" button in sidebar
- [ ] Should see: "✅ Connected! X tools available"
- [ ] Try navigating to example.com in the UI

## Step 7: Test Agent Task
- [ ] In Streamlit UI, go to "🤖 Agent Tasks" tab
- [ ] Enter task: "Go to example.com and extract the main heading"
- [ ] Click "Run Agent"
- [ ] Should complete successfully and show result

## Troubleshooting Checklist

### Container Stops Immediately
- [ ] Are you running with idle mode (`tail -f /dev/null`)? ✅
- [ ] Not running `docker run -d browseruse --mcp` directly? ✅

### "No API key found" Error
- [ ] `.env` file exists at `browser-use/docker-praveen/.env`? 
- [ ] `.env` file contains valid API key?
- [ ] No typos in environment variable name?
- [ ] Restart container: `docker restart browseruse-mcp`

### Connection Refused / Can't Connect
- [ ] Container is running: `docker ps | Select-String browseruse-mcp`
- [ ] Test manual exec works: `docker exec -i browseruse-mcp browser-use --mcp`
  - [ ] Should output JSON (press Ctrl+C to exit)
- [ ] Check container logs: `docker logs browseruse-mcp`

### Chromium Crashes
- [ ] Container started with `--shm-size=2g`? (automatically set by script)
- [ ] Check available memory: `docker stats browseruse-mcp`

### Permission Errors (Windows)
- [ ] Container running as root (`--user root`)? (automatically set by script)
- [ ] Data directory exists: `browser-use/data`?
- [ ] Data directory has correct permissions?

### Port Conflicts
- [ ] No other services on ports 9222 or 9242?
- [ ] Check: `netstat -ano | Select-String "9222"`
- [ ] If needed, stop conflicting services

## Verification Commands

```powershell
# Check container status
docker ps | Select-String browseruse-mcp

# View logs
docker logs browseruse-mcp

# Test manual MCP connection
docker exec -i browseruse-mcp browser-use --mcp
# (Press Ctrl+C to exit)

# Verify env variables loaded
docker exec browseruse-mcp env | Select-String OPENAI

# Check browser can start
docker exec browseruse-mcp browser-use --help

# Full test suite
python scripts/examples/test_browser_mcp.py
```

## Container Management Commands

```powershell
# Status
docker ps -a | Select-String browseruse-mcp

# Start (if stopped)
docker start browseruse-mcp

# Stop
docker stop browseruse-mcp

# Restart
docker restart browseruse-mcp

# View logs (live)
docker logs -f browseruse-mcp

# Remove container
docker rm -f browseruse-mcp

# Recreate container (with -Force flag)
.\scripts\maintenance\start_browser_mcp_container.ps1 -Force

# Shell access (debugging)
docker exec -it browseruse-mcp /bin/bash
```

## Quick Reference

### Files Created
```
docs/
  ├─ BROWSER_USE_MCP_INTEGRATION_GUIDE.md    (Complete guide)
  ├─ BROWSER_MCP_QUICK_START.md              (5-minute setup)
  └─ MCP_AGENT_REFERENCE.txt                 (Share with agents)

src/
  ├─ browser_mcp_client.py                   (Python MCP client)
  └─ browser_automation_page.py              (Streamlit UI)

scripts/
  ├─ examples/test_browser_mcp.py            (Test script)
  └─ maintenance/start_browser_mcp_container.ps1  (Container startup)

browser-use/
  └─ SETUP_MCP.md                            (Browser-use specific setup)

BROWSER_MCP_INTEGRATION_SUMMARY.md           (Integration summary)
BROWSER_MCP_SETUP_CHECKLIST.md               (This file)
```

### Python Usage
```python
from src.browser_mcp_client import BrowserUseMCPClient
import asyncio

async def main():
    client = BrowserUseMCPClient(mode="docker", docker_container="browseruse-mcp")
    try:
        await client.initialize()
        await client.navigate("https://example.com")
        content = await client.extract_content("h1")
        print(f"Result: {content}")
    finally:
        await client.close()

asyncio.run(main())
```

### Streamlit Usage
1. Start app: `streamlit run app.py`
2. Go to "🌐 Browser Automation" page
3. Click "Connect" in sidebar
4. Use Agent Tasks or Manual Control tabs

### Available Tools
- Navigation: `navigate()`, `go_back()`, `get_state()`
- Interaction: `click()`, `type_text()`, `scroll()`
- Extraction: `extract_content()`
- Tabs: `list_tabs()`, `switch_tab()`, `close_tab()`
- Sessions: `list_sessions()`, `close_session()`, `close_all()`
- Agent: `run_agent_task()` (autonomous task delegation)

## What to Share with Another Agent

**Copy-paste this text:**

```
Browser-Use MCP Server Connection Info:

Server Command (Docker):
  docker exec -i browseruse-mcp browser-use --mcp

Required Environment:
  - One of: OPENAI_API_KEY, ANTHROPIC_API_KEY, OPENROUTER_API_KEY

Protocol:
  - MCP over stdio (JSON-RPC 2.0)
  - Client spawns process via docker exec -i
  - Process stays alive while client connected

Available Tools:
  - browser_navigate, browser_click, browser_type, browser_scroll
  - browser_get_state, browser_extract_content, browser_go_back
  - browser_list_tabs, browser_switch_tab, browser_close_tab
  - browser_list_sessions, browser_close_session, browser_close_all
  - retry_with_browser_use_agent (autonomous task delegation)

Python Client:
  from src.browser_mcp_client import BrowserUseMCPClient
  client = BrowserUseMCPClient(mode="docker", docker_container="browseruse-mcp")
  await client.initialize()
  
Full Reference:
  See docs/MCP_AGENT_REFERENCE.txt for complete protocol specification
  and code examples.
```

## Success Criteria

✅ **Setup Complete When:**
- [ ] Container running and shows "Up" status
- [ ] Test script passes all checks
- [ ] Streamlit UI can connect successfully
- [ ] Agent task completes successfully
- [ ] No errors in container logs

✅ **Ready to Use When:**
- [ ] Can navigate to websites
- [ ] Can extract content
- [ ] Can run autonomous agent tasks
- [ ] Can see page state and screenshots
- [ ] Sessions close cleanly

## Next Steps After Setup

1. **Explore the UI**
   - [ ] Try different agent tasks
   - [ ] Use manual control to interact with pages
   - [ ] View browser state and screenshots

2. **Build Automation Workflows**
   - [ ] Identify repetitive web tasks
   - [ ] Create agent task templates
   - [ ] Document successful patterns

3. **Integrate with Your App**
   - [ ] Add browser automation to existing flows
   - [ ] Create custom browser tasks
   - [ ] Monitor usage and costs

4. **Share with Team**
   - [ ] Give `docs/MCP_AGENT_REFERENCE.txt` to other agents
   - [ ] Document your use cases
   - [ ] Share best practices

## Support Resources

- **Quick Start**: `docs/BROWSER_MCP_QUICK_START.md`
- **Full Guide**: `docs/BROWSER_USE_MCP_INTEGRATION_GUIDE.md`
- **Agent Reference**: `docs/MCP_AGENT_REFERENCE.txt`
- **Setup Guide**: `browser-use/SETUP_MCP.md`
- **Test Script**: `scripts/examples/test_browser_mcp.py`
- **Browser-Use Docs**: https://docs.browser-use.com
- **MCP Protocol**: https://spec.modelcontextprotocol.io

## Common Questions

**Q: Why does the container need to stay idle?**
A: MCP requires stdio communication. The idle container stays running so we can spawn MCP processes via `docker exec -i` when clients connect.

**Q: Can multiple agents connect simultaneously?**
A: Yes! Each client connection spawns a separate MCP process and browser instance.

**Q: What happens if I restart the container?**
A: All browser sessions close. Clients need to reconnect. No data is lost (saved in ./data directory).

**Q: How much does this cost?**
A: Only the LLM API calls for agent decision-making. Browser operations themselves are free. Autonomous agent tasks use more LLM calls than manual control.

**Q: Can I run this without Docker?**
A: Yes, run `uvx browser-use --mcp` locally and update client mode to "local".

---

**Current Status**: ⬜ Not Started | ⏳ In Progress | ✅ Complete

**Last Updated**: {{DATE}}

**Notes**:
```
(Add your notes here as you go through the setup)
```


