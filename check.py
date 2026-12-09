"""Check the local MCP protocol handshake and advertised tools without using an AI model."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from darktable_discovery import look_design_guide
from mcp_lighting import LIGHTING_GUIDANCE

ROOT = Path(__file__).resolve().parent


def check(name, launcher, expected):
    requests = [
        {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18",
         "clientInfo": {"name": "installation-check", "version": "1"}, "capabilities": {}}},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/list", "params": {}},
        {"id": 3, "method": "tools/call", "params": {
            "name": "discover", "arguments": {"section": "guide", "name": "look-design"}}},
        {"id": 4, "method": "tools/call", "params": {
            "name": "discover", "arguments": {"section": "guide", "name": "lighting"}}},
    ]
    payload = "".join(json.dumps({"jsonrpc": "2.0", **message}) + "\n" for message in requests)
    result = subprocess.run([sys.executable, str(launcher), "local"], input=payload,
                            encoding="utf-8", errors="replace", capture_output=True, timeout=90)
    if result.returncode:
        raise RuntimeError(f"{name} failed to start: {result.stderr.strip()}")
    replies = {row.get("id"): row for row in map(json.loads, result.stdout.splitlines())}
    identity = replies[1]["result"]["serverInfo"]["name"]
    tools = replies[2]["result"]["tools"]
    if identity != name or len(tools) != expected:
        raise RuntimeError(f"{name} returned identity {identity} and {len(tools)} tools")
    instructions = replies[1]["result"].get("instructions", "")
    if "look-design" not in instructions or "discover" not in {tool["name"] for tool in tools}:
        raise RuntimeError(f"{name} is missing look-design discovery")
    for request_id, guidance in ((3, look_design_guide()), (4, LIGHTING_GUIDANCE)):
        reply = replies[request_id]["result"]
        if reply.get("isError") or reply["content"][0]["text"] != guidance:
            raise RuntimeError(f"{name} returned unexpected discovery guidance for request {request_id}")
    print(f"{identity}: connected, {len(tools)} tools, look-design and lighting guidance verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["both", "official", "personal"], default="both")
    variant = parser.parse_args().variant
    try:
        if variant != "personal":
            check("darktable-mcp", ROOT / "official/launch.py", 22)
        if variant != "official":
            check("darktable-personal", ROOT / "launch.py", 24)
    except (OSError, RuntimeError, KeyError, ValueError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Connection check failed: {exc}")
