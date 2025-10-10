# Browser-Use MCP Quick Reference Card

**Keep this open while working with browser automation.**

---

## 🚀 Quick Commands

### Start Container
```powershell
.\scripts\maintenance\start_browser_mcp_container.ps1
```

### Test Connection
```powershell
python scripts/examples/test_browser_mcp.py
```

### Start UI
```powershell
streamlit run app.py
# Navigate to: 🌐 Browser Automation
```

### Check Status
```powershell
docker ps | Select-String browseruse-mcp
```

---

## 🔧 Container Management

| Action | Command |
|--------|---------|
| **Status** | `docker ps \| Select-String browseruse-mcp` |
| **Start** | `docker start browseruse-mcp` |
| **Stop** | `docker stop browseruse-mcp` |
| **Restart** | `docker restart browseruse-mcp` |
| **Logs** | `docker logs browseruse-mcp` |
| **Remove** | `docker rm -f browseruse-mcp` |
| **Recreate** | `.\scripts\maintenance\start_browser_mcp_container.ps1 -Force` |

---

## 🛠️ Available Tools

### Navigation
| Tool | Description | Example |
|------|-------------|---------|
| `navigate(url)` | Go to URL | `await client.navigate("https://example.com")` |
| `go_back()` | Browser back | `await client.go_back()` |
| `get_state()` | Get page info | `state = await client.get_state()` |

### Interaction
| Tool | Description | Example |
|------|-------------|---------|
| `click(selector)` | Click element | `await client.click("button#submit")` |
| `type_text(sel, txt)` | Type text | `await client.type_text("#email", "user@example.com")` |
| `scroll(dir, amt)` | Scroll page | `await client.scroll("down", 500)` |

### Extraction
| Tool | Description | Example |
|------|-------------|---------|
| `extract_content(sel)` | Extract text | `text = await client.extract_content("h1")` |

### Tabs
| Tool | Description | Example |
|------|-------------|---------|
| `list_tabs()` | List tabs | `tabs = await client.list_tabs()` |
| `switch_tab(id)` | Switch tab | `await client.switch_tab(tab_id)` |
| `close_tab(id)` | Close tab | `await client.close_tab(tab_id)` |

### Agent
| Tool | Description | Example |
|------|-------------|---------|
| `run_agent_task(task)` | Autonomous task | `await client.run_agent_task("search GitHub for browser-use")` |

---

## 💻 Code Templates

### Basic Connection
```python
from src.browser_mcp_client import BrowserUseMCPClient
import asyncio

async def main():
    client = BrowserUseMCPClient(mode="docker", 
                                 docker_container="browseruse-mcp")
    try:
        await client.initialize()
        # Your code here
    finally:
        await client.close()

asyncio.run(main())
```

### Simple Scraping
```python
await client.initialize()
await client.navigate("https://example.com")
heading = await client.extract_content("h1")
print(f"Heading: {heading}")
```

### Form Automation
```python
await client.navigate("https://form.com")
await client.type_text("#name", "John Doe")
await client.type_text("#email", "john@example.com")
await client.click("button[type='submit']")
```

### Autonomous Agent
```python
result = await client.run_agent_task(
    "Go to company.com/pricing and extract all plan prices"
)
print(result)
```

---

## 🐛 Troubleshooting

| Problem | Quick Fix |
|---------|-----------|
| **Container stops** | Use idle mode (automatic in startup script) |
| **No API key** | Check `.env` file, restart container |
| **Can't connect** | Verify: `docker ps \| Select-String browseruse-mcp` |
| **Chromium crash** | Use `--shm-size=2g` (automatic in startup script) |
| **Permission error** | Use `--user root` (automatic in startup script) |

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `src/browser_mcp_client.py` | Python MCP client |
| `src/browser_automation_page.py` | Streamlit UI |
| `scripts/examples/test_browser_mcp.py` | Test script |
| `docs/MCP_AGENT_REFERENCE.txt` | Share with agents |
| `browser-use/docker-praveen/.env` | API keys config |

---

## 📚 Documentation

- **Quick Start**: `docs/BROWSER_MCP_QUICK_START.md` (5 min setup)
- **Full Guide**: `docs/BROWSER_USE_MCP_INTEGRATION_GUIDE.md` (complete reference)
- **Agent Reference**: `docs/MCP_AGENT_REFERENCE.txt` (protocol spec)
- **Setup Guide**: `browser-use/SETUP_MCP.md` (detailed setup)
- **Checklist**: `BROWSER_MCP_SETUP_CHECKLIST.md` (setup checklist)

---

## 🎯 Common Use Cases

### Web Scraping
```python
await client.navigate("https://site.com")
content = await client.extract_content(".main-content")
```

### Research
```python
result = await client.run_agent_task(
    "Search Google for 'browser automation' and extract top 5 results"
)
```

### Testing
```python
state = await client.get_state()
assert "Expected Title" in state['title']
```

### Monitoring
```python
await client.navigate("https://status.example.com")
status = await client.extract_content(".status-indicator")
```

---

## ⚙️ Configuration

### Required (`.env` file)
```bash
# At least ONE of these:
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
OPENROUTER_API_KEY=sk-or-...
```

### Optional (`.env` file)
```bash
BROWSER_USE_HEADLESS=false  # Show browser window
BROWSER_USE_DISABLE_SECURITY=true  # For testing only
```

---

## 🔗 Connection Details (Share with Agents)

**Command**: `docker exec -i browseruse-mcp browser-use --mcp`

**Protocol**: MCP over stdio (JSON-RPC 2.0)

**Environment**: One of OPENAI_API_KEY, ANTHROPIC_API_KEY, OPENROUTER_API_KEY

**Transport**: stdin/stdout communication

**Client**: `BrowserUseMCPClient` in `src/browser_mcp_client.py`

---

## ✅ Health Check

Run this to verify everything works:
```powershell
# 1. Container running?
docker ps | Select-String browseruse-mcp

# 2. Connection works?
python scripts/examples/test_browser_mcp.py

# 3. UI works?
streamlit run app.py
# Go to Browser Automation page, click Connect
```

---

## 📞 Support

- **Issues**: Check `docs/BROWSER_USE_MCP_INTEGRATION_GUIDE.md` troubleshooting
- **Logs**: `docker logs browseruse-mcp`
- **Test**: `python scripts/examples/test_browser_mcp.py`
- **Recreate**: `.\scripts\maintenance\start_browser_mcp_container.ps1 -Force`

---

**Status Indicators**
- 🟢 Connected - Client attached, browser ready
- 🔴 Not Connected - Click Connect button
- ⚠️ Error - Check logs: `docker logs browseruse-mcp`

---

**Version**: 1.0
**Updated**: 2025-10-10
**Project**: ApiCallMaster Browser-Use MCP Integration


