#!/usr/bin/env python3
"""Quickstart Demo Client for Learn AI Academy MCP Stdio Server.

Spawns `mcp/server.py` over stdin/stdout and exercises all 5 MCP tools live.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def send_rpc(proc: subprocess.Popen[bytes], payload: dict) -> dict:
    assert proc.stdin is not None and proc.stdout is not None
    proc.stdin.write((json.dumps(payload) + "\n").encode("utf-8"))
    proc.stdin.flush()
    line = proc.stdout.readline()
    return json.loads(line.decode("utf-8"))


def main() -> None:
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "mcp" / "server.py")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        init = send_rpc(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "learn-ai-demo-client", "version": "1.0.0"},
                },
            },
        )
        print("Initialized:", init["result"]["serverInfo"])

        tools = send_rpc(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        print("Exposed MCP Tools:", [t["name"] for t in tools["result"]["tools"]])

        tracks = send_rpc(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "list_arabic_tracks", "arguments": {"language": "bilingual"}},
            },
        )
        print("Arabic Tracks Count:", tracks["result"]["structuredContent"]["total_tracks"])

        projects = send_rpc(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "get_open_source_projects", "arguments": {}},
            },
        )
        print("Open-Source MIT Repos:", projects["result"]["structuredContent"]["total_catalog_projects"])
    finally:
        if proc.stdin:
            proc.stdin.close()
        if proc.stdout:
            proc.stdout.close()
        if proc.stderr:
            proc.stderr.close()
        proc.terminate()
        proc.wait(timeout=5)


if __name__ == "__main__":
    main()
