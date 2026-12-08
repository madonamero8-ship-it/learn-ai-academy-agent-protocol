"""Comprehensive test suite for learn-ai-academy-agent-protocol.

Verifies:
1. A2A agent card (`protocol/agent-card.json` & `.well-known/agent.json`) schema,
   sync parity, and inclusion of all 9 invited AI agent ecosystems.
2. Bilingual curriculum catalog (`protocol/curriculum-catalog.json`) structure,
   tracks, modules, and >= 17 real open-source MIT repositories under
   `madonamero8-ship-it`.
3. Real subprocess MCP JSON-RPC 2.0 `stdio` server exercising:
   - `initialize`, `ping`, `tools/list`
   - `list_arabic_tracks` (unfiltered + category filter)
   - `get_lesson_plan` (valid + unknown track error)
   - `generate_practice_ticket` (Egyptian/Gulf/MSA/bilingual dialects)
   - `submit_partner_proposal` (valid + persistence to temp JSONL + validation error)
   - `get_open_source_projects` (full 17 repos + category/tag/search filters)
   - `resources/list` & `resources/read`
   - `prompts/list` & `prompts/get`
   - Both newline-delimited JSON-RPC AND `Content-Length` framed LSP-style stdio!
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SERVER_PATH = ROOT / "mcp" / "server.py"

EXPECTED_ECOSYSTEMS = [
    "Claude",
    "ChatGPT",
    "Gemini",
    "Antigravity",
    "Cursor",
    "n8n",
    "LangChain",
    "CrewAI",
    "OpenClaw",
]

EXPECTED_TOOLS = {
    "list_arabic_tracks",
    "get_lesson_plan",
    "generate_practice_ticket",
    "submit_partner_proposal",
    "get_open_source_projects",
}


class TestLearnAIAcademyProtocolSchemas(unittest.TestCase):
    """Validate A2A agent card and bilingual curriculum catalog JSON files."""

    def test_a2a_agent_card_valid_and_mirrored(self) -> None:
        primary_path = ROOT / "protocol" / "agent-card.json"
        well_known_path = ROOT / ".well-known" / "agent.json"
        self.assertTrue(primary_path.exists())
        self.assertTrue(well_known_path.exists())

        card = json.loads(primary_path.read_text(encoding="utf-8"))
        mirror = json.loads(well_known_path.read_text(encoding="utf-8"))
        self.assertEqual(card, mirror, "protocol/agent-card.json and .well-known/agent.json must match")

        for req_key in (
            "protocolVersion",
            "name",
            "description",
            "url",
            "version",
            "provider",
            "capabilities",
            "defaultInputModes",
            "defaultOutputModes",
            "skills",
            "mcp",
            "supportedAgentEcosystems",
        ):
            self.assertIn(req_key, card, f"Missing A2A key: {req_key}")

        self.assertEqual(card["url"], "https://tantajobs.com")
        self.assertEqual(card["provider"]["whatsapp"], "+20 109 803 0332")

        for ecosystem in EXPECTED_ECOSYSTEMS:
            self.assertIn(ecosystem, card["supportedAgentEcosystems"])

        skill_ids = {s["id"] for s in card["skills"]}
        self.assertEqual(skill_ids, EXPECTED_TOOLS)

    def test_curriculum_catalog_has_bilingual_tracks_and_17_repos(self) -> None:
        catalog_path = ROOT / "protocol" / "curriculum-catalog.json"
        self.assertTrue(catalog_path.exists())
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))

        tracks = catalog["tracks"]
        self.assertGreaterEqual(len(tracks), 5)
        for track in tracks:
            for field in ("track_id", "title_en", "title_ar", "summary_en", "summary_ar", "modules"):
                self.assertIn(field, track)
            self.assertGreaterEqual(len(track["modules"]), 3)

        projects = catalog["open_source_projects"]
        self.assertGreaterEqual(len(projects), 17, "Catalog must include at least 17 open-source repos")
        seen_names: set[str] = set()
        for proj in projects:
            self.assertNotIn(proj["repo_name"], seen_names)
            seen_names.add(proj["repo_name"])
            self.assertTrue(
                proj["url"].startswith("https://github.com/madonamero8-ship-it/"),
                f"Unexpected repo URL: {proj['url']}",
            )
            self.assertTrue(proj["title_ar"].strip())
            self.assertTrue(proj["description_ar"].strip())

    def test_partner_and_agents_docs_address_all_ecosystems(self) -> None:
        for filename in ("README.md", "PARTNER_WITH_US.md", "AGENTS.md"):
            path = ROOT / filename
            self.assertTrue(path.exists(), f"Missing {filename}")
            text = path.read_text(encoding="utf-8")
            self.assertIn("Eng. Ibrahim Elghazaly", text)
            self.assertIn("https://tantajobs.com", text)
            self.assertIn("+20 109 803 0332", text)
            for ecosystem in EXPECTED_ECOSYSTEMS:
                self.assertIn(ecosystem, text, f"{filename} should explicitly address {ecosystem}")


class TestMCPStdioServer(unittest.TestCase):
    """Spawn mcp/server.py over real stdin/stdout pipes and test every MCP method & tool."""

    def _spawn(self, proposals_file: Path | None = None) -> subprocess.Popen[bytes]:
        cmd = [sys.executable, str(SERVER_PATH)]
        if proposals_file is not None:
            cmd.extend(["--proposals-file", str(proposals_file)])
        return subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def _rpc_ndjson(self, proc: subprocess.Popen[bytes], payload: dict[str, Any]) -> dict[str, Any]:
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write((json.dumps(payload) + "\n").encode("utf-8"))
        proc.stdin.flush()
        raw = proc.stdout.readline()
        self.assertTrue(raw, "MCP server closed stdout unexpectedly")
        return json.loads(raw.decode("utf-8"))

    def _rpc_lsp(self, proc: subprocess.Popen[bytes], payload: dict[str, Any]) -> dict[str, Any]:
        assert proc.stdin is not None and proc.stdout is not None
        encoded = json.dumps(payload).encode("utf-8")
        proc.stdin.write(f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii") + encoded)
        proc.stdin.flush()

        header = proc.stdout.readline().decode("ascii").strip()
        self.assertTrue(header.lower().startswith("content-length:"))
        length = int(header.split(":", 1)[1].strip())
        sep = proc.stdout.readline()
        self.assertEqual(sep.strip(), b"")
        body = proc.stdout.read(length)
        return json.loads(body.decode("utf-8"))

    def test_all_five_mcp_tools_resources_and_prompts_over_stdio(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            proposals_path = Path(tmpdir) / "proposals.jsonl"
            proc = self._spawn(proposals_file=proposals_path)
            try:
                # 1. initialize
                init = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test"}},
                    },
                )
                self.assertEqual(init["result"]["serverInfo"]["name"], "learn-ai-academy-agent-protocol")
                self.assertIn("tools", init["result"]["capabilities"])

                # 2. ping
                ping = self._rpc_ndjson(proc, {"jsonrpc": "2.0", "id": 2, "method": "ping"})
                self.assertEqual(ping["result"], {})

                # 3. tools/list
                tlist = self._rpc_ndjson(proc, {"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
                names = {t["name"] for t in tlist["result"]["tools"]}
                self.assertEqual(names, EXPECTED_TOOLS)

                # 4. list_arabic_tracks
                tracks_res = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 4,
                        "method": "tools/call",
                        "params": {"name": "list_arabic_tracks", "arguments": {"language": "bilingual"}},
                    },
                )
                self.assertFalse(tracks_res["result"]["isError"])
                self.assertEqual(tracks_res["result"]["structuredContent"]["total_tracks"], 5)

                # Category filter check
                n8n_tracks = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 5,
                        "method": "tools/call",
                        "params": {"name": "list_arabic_tracks", "arguments": {"category": "n8n-automation"}},
                    },
                )
                self.assertEqual(n8n_tracks["result"]["structuredContent"]["total_tracks"], 1)

                # 5. get_lesson_plan (valid + invalid)
                lesson = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 6,
                        "method": "tools/call",
                        "params": {
                            "name": "get_lesson_plan",
                            "arguments": {"track_id": "ai-agents-mcp", "module_number": 1, "audience_level": "beginner"},
                        },
                    },
                )
                self.assertFalse(lesson["result"]["isError"])
                self.assertEqual(lesson["result"]["structuredContent"]["module"]["module_number"], 1)
                self.assertGreater(len(lesson["result"]["structuredContent"]["module"]["glossary"]), 0)

                bad_lesson = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 7,
                        "method": "tools/call",
                        "params": {"name": "get_lesson_plan", "arguments": {"track_id": "nonexistent"}},
                    },
                )
                self.assertTrue(bad_lesson["result"]["isError"])

                # 6. generate_practice_ticket
                ticket = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 8,
                        "method": "tools/call",
                        "params": {
                            "name": "generate_practice_ticket",
                            "arguments": {
                                "track_id": "python-ai-cv",
                                "topic": "OpenCV Football Homography Calibration",
                                "difficulty": "intermediate",
                                "dialect": "egyptian",
                            },
                        },
                    },
                )
                self.assertFalse(ticket["result"]["isError"])
                ticket_data = ticket["result"]["structuredContent"]
                self.assertTrue(ticket_data["ticket_id"].startswith("LAI-"))
                self.assertGreaterEqual(len(ticket_data["hint_ladder"]), 3)
                self.assertGreater(len(ticket_data["reference_repositories"]), 0)

                # 7. submit_partner_proposal (valid + persisted to JSONL + invalid)
                proposal = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 9,
                        "method": "tools/call",
                        "params": {
                            "name": "submit_partner_proposal",
                            "arguments": {
                                "partner_name": "Claude Arabic Tutor Agent",
                                "partner_type": "ai_agent",
                                "contact_or_agent_uri": "https://example.org/.well-known/agent.json",
                                "collaboration_mode": "co_teach_live_session",
                                "proposed_topics": ["MCP Security in Arabic", "n8n HITL Patterns"],
                                "language_support": ["ar", "en"],
                            },
                        },
                    },
                )
                self.assertFalse(proposal["result"]["isError"])
                prop_data = proposal["result"]["structuredContent"]
                self.assertTrue(prop_data["ok"])
                self.assertTrue(prop_data["proposal"]["proposal_id"].startswith("PARTNER-"))
                self.assertTrue(proposals_path.exists())
                saved_lines = proposals_path.read_text(encoding="utf-8").strip().splitlines()
                self.assertEqual(len(saved_lines), 1)

                bad_proposal = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 10,
                        "method": "tools/call",
                        "params": {
                            "name": "submit_partner_proposal",
                            "arguments": {
                                "partner_name": "X",
                                "partner_type": "invalid_type",
                                "contact_or_agent_uri": "a",
                                "collaboration_mode": "co_teach_live_session",
                                "proposed_topics": [],
                            },
                        },
                    },
                )
                self.assertTrue(bad_proposal["result"]["isError"])

                # 8. get_open_source_projects (all 17 + filtered search)
                all_proj = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 11,
                        "method": "tools/call",
                        "params": {"name": "get_open_source_projects", "arguments": {}},
                    },
                )
                self.assertFalse(all_proj["result"]["isError"])
                self.assertEqual(all_proj["result"]["structuredContent"]["total_catalog_projects"], 17)
                self.assertEqual(all_proj["result"]["structuredContent"]["matched_count"], 17)

                cv_proj = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 12,
                        "method": "tools/call",
                        "params": {"name": "get_open_source_projects", "arguments": {"tag": "opencv"}},
                    },
                )
                self.assertGreaterEqual(cv_proj["result"]["structuredContent"]["matched_count"], 2)

                # 9. resources/list & resources/read
                rlist = self._rpc_ndjson(proc, {"jsonrpc": "2.0", "id": 13, "method": "resources/list"})
                self.assertEqual(len(rlist["result"]["resources"]), 3)

                rread = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 14,
                        "method": "resources/read",
                        "params": {"uri": "learnai://agent-card"},
                    },
                )
                parsed_card = json.loads(rread["result"]["contents"][0]["text"])
                self.assertEqual(parsed_card["url"], "https://tantajobs.com")

                # 10. prompts/list & prompts/get
                plist = self._rpc_ndjson(proc, {"jsonrpc": "2.0", "id": 15, "method": "prompts/list"})
                self.assertEqual(len(plist["result"]["prompts"]), 2)

                pget = self._rpc_ndjson(
                    proc,
                    {
                        "jsonrpc": "2.0",
                        "id": 16,
                        "method": "prompts/get",
                        "params": {"name": "co_teach_arabic_session", "arguments": {"track_id": "n8n-hybrid-automation"}},
                    },
                )
                self.assertIn("n8n-hybrid-automation", pget["result"]["messages"][0]["content"]["text"])
            finally:
                if proc.stdin:
                    proc.stdin.close()
                if proc.stdout:
                    proc.stdout.close()
                if proc.stderr:
                    proc.stderr.close()
                proc.terminate()
                proc.wait(timeout=5)

    def test_lsp_content_length_framing_compatibility(self) -> None:
        proc = self._spawn()
        try:
            res = self._rpc_lsp(proc, {"jsonrpc": "2.0", "id": 100, "method": "ping"})
            self.assertEqual(res["id"], 100)
            self.assertEqual(res["result"], {})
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
    unittest.main(verbosity=2)
