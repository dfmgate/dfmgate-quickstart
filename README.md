# DFMGate Quickstart

Validate single-part `.step` files for manufacturability (DFM) from your terminal, your scripts, or your AI agent.
DFMGate returns a deterministic **pass / warn / fail** verdict with structured JSON findings and a downloadable PDF report.

- 🌐 Web UI (free, no login): **https://dfmgate.com**
- 🔌 REST API: `POST https://api.dfmgate.com/v1/validate`
- 🤖 MCP Server: `https://api.dfmgate.com/mcp`
- 🔑 API key / MCP beta: **https://dfmgate.com/#waitlist**

## Supported manufacturing processes

| Process | Coverage | API slug |
|---|---|---|
| CNC Milling | 3-axis | `cnc_milling` |
| CNC Turning | 2-axis | `cnc_turning` |
| Sheet Metal | Laser cutting & bending | `sheet_metal_laser` |
| 3D Printing | FDM | `fdm_3d_print` |

Tolerance profiles: `economy`, `standard` (default), `precision`.

## 1. Get an API key

REST and MCP both authenticate with an `X-API-Key` header. Request a free beta key at https://dfmgate.com/#waitlist, then:

```bash
export DFMGATE_API_KEY="YOUR_DFMGATE_API_KEY"
```

## 2. MCP setup

### Cursor

Copy [`mcp-cursor.json`](mcp-cursor.json) into `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (per project):

```json
{
  "mcpServers": {
    "dfmgate": {
      "url": "https://api.dfmgate.com/mcp",
      "headers": { "X-API-Key": "YOUR_DFMGATE_API_KEY" }
    }
  }
}
```

### Claude Desktop

Merge [`mcp-claude-desktop.json`](mcp-claude-desktop.json) into `claude_desktop_config.json`
(macOS: `~/Library/Application Support/Claude/`, Windows: `%APPDATA%\Claude\`). It uses `mcp-remote` (requires Node.js) to reach the remote server:

```json
{
  "mcpServers": {
    "dfmgate": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://api.dfmgate.com/mcp", "--header", "X-API-Key:${DFMGATE_API_KEY}"],
      "env": { "DFMGATE_API_KEY": "YOUR_DFMGATE_API_KEY" }
    }
  }
}
```

Restart the client. Available tools:

- `validate_step_dfm` — validate a `.step` part against one or more processes
- `list_dfm_profiles` — list the available DFM profiles

Raw JSON-RPC example:

```bash
curl -sS https://api.dfmgate.com/mcp \
  -H "X-API-Key: $DFMGATE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_dfm_profiles"}}'
```

## 3. REST API

### curl

```bash
git clone https://github.com/dfmgate/dfmgate-quickstart.git && cd dfmgate-quickstart

curl -sS -H "X-API-Key: $DFMGATE_API_KEY" \
  -F file=@examples/sample-cnc-pocket-bracket.step \
  -F processes=cnc_milling,fdm_3d_print \
  -F profile=standard \
  https://api.dfmgate.com/v1/validate
```

A ready-to-use sample part is included: [`examples/sample-cnc-pocket-bracket.step`](examples/sample-cnc-pocket-bracket.step). Replace it with your own `.step` file anytime.

Or run the script: `./examples/analyze_step.sh examples/sample-cnc-pocket-bracket.step cnc_milling standard`

### Optional parameters

| Field | Type | Description |
|---|---|---|
| `include_mesh` | `true` / `false` (default `false`) | Also returns a triangulated 3D mesh of the part, for interactive visualization of the flagged faces. |
| `machine_limits` | JSON object | Custom shop constraints that override profile defaults, e.g. `{"min_tool_diameter_mm": 12.0}`. |

```bash
curl -sS -H "X-API-Key: $DFMGATE_API_KEY" \
  -F file=@examples/sample-cnc-pocket-bracket.step \
  -F processes=cnc_milling \
  -F profile=standard \
  -F include_mesh=true \
  -F 'machine_limits={"min_tool_diameter_mm": 12.0}' \
  https://api.dfmgate.com/v1/validate
```

### Python

```python
import os, requests

with open("examples/sample-cnc-pocket-bracket.step", "rb") as fh:
    r = requests.post(
        "https://api.dfmgate.com/v1/validate",
        headers={"X-API-Key": os.environ["DFMGATE_API_KEY"]},
        files={"file": fh},
        data={"processes": "cnc_milling,fdm_3d_print", "profile": "standard"},
        timeout=120,
    )
print(r.json())
```

Full example with argument parsing: [`examples/analyze_step.py`](examples/analyze_step.py)

```bash
pip install requests
python3 examples/analyze_step.py examples/sample-cnc-pocket-bracket.step --processes cnc_milling --profile standard
```

## Privacy: EU-hosted, Zero File Retention

DFMGate runs in the EU (Germany). Uploaded files are discarded immediately after validation — **never stored and never used for AI training**.

## Newsletter & Pro waitlist

📬 Get product updates, new DFM checks and early access to the Pro roadmap (Auto-Fix Geometry, automated RFQ quoting, simulation suite, complex assemblies): subscribe at **https://dfmgate.com**.

Questions or integration ideas? Open an issue or write to hello@dfmgate.com.

## License

[MIT](LICENSE) © 2026 DFMGate
