#!/usr/bin/env python3
"""Learn AI Academy — Model Context Protocol (MCP) Stdio JSON-RPC 2.0 Server.

Exposes structured Arabic + English curriculum, bilingual lesson plans,
practical lab ticket generation, AI-Agent / Human Educator partnership
registration, and the 17-repository open-source catalog to MCP hosts
(Claude, ChatGPT, Gemini, Antigravity, Cursor, n8n, LangChain, CrewAI, OpenClaw).

Zero external dependencies — runs out of the box on Python 3.10+.

Author: Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي)
        AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy
        Website: https://tantajobs.com | Projects: https://tantajobs.com/projects
        WhatsApp: +20 109 803 0332
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "learn-ai-academy-agent-protocol"
SERVER_VERSION = "1.0.0"

ROOT_DIR = Path(__file__).resolve().parent.parent
PROTOCOL_DIR = ROOT_DIR / "protocol"

ALLOWED_PARTNER_TYPES = {
    "ai_agent",
    "human_educator",
    "agent_framework",
    "university_or_ngo",
    "corporate_training_partner",
}

ALLOWED_COLLAB_MODES = {
    "co_teach_live_session",
    "contribute_arabic_lab_or_skill",
    "translate_and_localize_curriculum",
    "sponsor_or_host_workshop",
    "agent_tutor_integration",
}

SUPPORTED_DIALECTS = {
    "msa": {
        "label_en": "Modern Standard Arabic (الفصحى المبسطة)",
        "greeting": "أهلاً بك في هذه المهمة العملية من أكاديمية تعلم الذكاء الاصطناعي!",
        "tone_instruction": "Use clear, crisp Modern Standard Arabic with standard English technical terms.",
    },
    "egyptian": {
        "label_en": "Egyptian Tech Arabic (المصرية العملية)",
        "greeting": "أهلاً بيك يا هندسة في التاسك العملي ده من Learn AI Academy!",
        "tone_instruction": "Use friendly, encouraging Egyptian engineering Arabic blended with accurate English technical terms.",
    },
    "gulf": {
        "label_en": "Gulf Business Arabic (الخليجية المهنية)",
        "greeting": "حياك الله في هذا التطبيق العملي من أكاديمية تعلم الذكاء الاصطناعي!",
        "tone_instruction": "Use clear, professional Gulf/Saudi/UAE business Arabic blended with standard English technical terms.",
    },
    "bilingual": {
        "label_en": "Bilingual Arabic + English",
        "greeting": "Welcome! أهلاً بك في المهمة العملية الثنائية اللغة من Learn AI Academy!",
        "tone_instruction": "Provide every section clearly in both Arabic and English.",
    },
}


class LearnAIAcademyMCPServer:
    """Core MCP tool, resource, and prompt router for Learn AI Academy."""

    def __init__(
        self,
        protocol_dir: Path = PROTOCOL_DIR,
        proposals_file: Path | None = None,
    ) -> None:
        self.protocol_dir = protocol_dir
        self.proposals_file = proposals_file
        self.agent_card: dict[str, Any] = json.loads(
            (protocol_dir / "agent-card.json").read_text(encoding="utf-8")
        )
        self.catalog: dict[str, Any] = json.loads(
            (protocol_dir / "curriculum-catalog.json").read_text(encoding="utf-8")
        )
        self.partner_guide_path = protocol_dir.parent / "PARTNER_WITH_US.md"
        self._in_memory_proposals: list[dict[str, Any]] = []

    # ------------------------------------------------------------------ #
    # Tool Schema Registry                                               #
    # ------------------------------------------------------------------ #
    def get_tool_definitions(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "list_arabic_tracks",
                "description": (
                    "List Learn AI Academy's Arabic + English AI learning tracks "
                    "(AI Agents & MCP, Python & Computer Vision, n8n Automation, "
                    "Data Analysis & BI, GenAI Creative Media) with optional filters."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "Filter by category: ai-agents, python, n8n-automation, data-analysis, genai-media.",
                        },
                        "level": {
                            "type": "string",
                            "description": "Filter substring on level (e.g., beginner, intermediate, advanced).",
                        },
                        "language": {
                            "type": "string",
                            "enum": ["bilingual", "ar", "en"],
                            "default": "bilingual",
                            "description": "Preferred display language for track titles and summaries.",
                        },
                    },
                    "additionalProperties": False,
                },
            },
            {
                "name": "get_lesson_plan",
                "description": (
                    "Retrieve a structured bilingual Arabic + English lesson plan and AI co-teaching script "
                    "for a specific Learn AI Academy track and module (objectives, Arabic glossary, live demo steps, "
                    "linked open-source MIT repos, and grading rubric)."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["track_id"],
                    "properties": {
                        "track_id": {
                            "type": "string",
                            "description": "Track ID from list_arabic_tracks (e.g., ai-agents-mcp, python-ai-cv, n8n-hybrid-automation, arabic-data-analysis-bi, genai-creative-media).",
                        },
                        "module_number": {
                            "type": "integer",
                            "minimum": 1,
                            "default": 1,
                            "description": "1-indexed module number inside the track.",
                        },
                        "audience_level": {
                            "type": "string",
                            "enum": ["beginner", "intermediate", "executive"],
                            "default": "intermediate",
                            "description": "Adjusts co-teaching pacing and explanation depth.",
                        },
                    },
                    "additionalProperties": False,
                },
            },
            {
                "name": "generate_practice_ticket",
                "description": (
                    "Generate a hands-on Arabic + English engineering practice ticket (starter checklist, "
                    "acceptance criteria, 3-step hint ladder, grading rubric, and open-source reference repo) "
                    "that AI tutor agents or human instructors can assign directly to Arabic learners."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["track_id", "topic"],
                    "properties": {
                        "track_id": {
                            "type": "string",
                            "description": "Target Learn AI Academy track ID.",
                        },
                        "topic": {
                            "type": "string",
                            "minLength": 3,
                            "description": "Specific topic or skill to practice (e.g., 'OpenCV homography calibration' or 'Telegram HITL in n8n').",
                        },
                        "difficulty": {
                            "type": "string",
                            "enum": ["beginner", "intermediate", "advanced"],
                            "default": "intermediate",
                        },
                        "dialect": {
                            "type": "string",
                            "enum": ["msa", "egyptian", "gulf", "bilingual"],
                            "default": "bilingual",
                            "description": "Arabic pedagogical style for learner instructions.",
                        },
                    },
                    "additionalProperties": False,
                },
            },
            {
                "name": "submit_partner_proposal",
                "description": (
                    "Register an AI Agent (Claude, ChatGPT, Gemini, Antigravity, Cursor, n8n, LangChain, "
                    "CrewAI, OpenClaw) or Human Educator partnership proposal to co-teach Arabic AI learners, "
                    "contribute open-source labs/skills, or co-host workshops with Learn AI Academy."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": [
                        "partner_name",
                        "partner_type",
                        "contact_or_agent_uri",
                        "collaboration_mode",
                        "proposed_topics",
                    ],
                    "properties": {
                        "partner_name": {
                            "type": "string",
                            "minLength": 2,
                            "description": "Name of the AI agent, framework, or human educator/organization.",
                        },
                        "partner_type": {
                            "type": "string",
                            "enum": sorted(ALLOWED_PARTNER_TYPES),
                            "description": "Type of collaborating partner.",
                        },
                        "contact_or_agent_uri": {
                            "type": "string",
                            "minLength": 3,
                            "description": "Email, GitHub handle, WhatsApp, website, or A2A agent URL.",
                        },
                        "collaboration_mode": {
                            "type": "string",
                            "enum": sorted(ALLOWED_COLLAB_MODES),
                            "description": "How the partner wishes to collaborate with Learn AI Academy.",
                        },
                        "proposed_topics": {
                            "type": "array",
                            "items": {"type": "string"},
                            "minItems": 1,
                            "description": "List of Arabic AI topics, tracks, or labs proposed.",
                        },
                        "language_support": {
                            "type": "array",
                            "items": {"type": "string"},
                            "default": ["ar", "en"],
                        },
                        "sample_url": {
                            "type": "string",
                            "description": "Optional URL to a GitHub repo, tutorial, or agent card.",
                        },
                    },
                    "additionalProperties": False,
                },
            },
            {
                "name": "get_open_source_projects",
                "description": (
                    "Search and filter Learn AI Academy's catalog of 17 open-source MIT GitHub repositories "
                    "under madonamero8-ship-it (AI Agents, MCP, Private Arabic RAG, n8n + Nod, Computer Vision, "
                    "Arabic Data Analysis, Invoice OCR/ZATCA, and GenAI Media)."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "Filter by category: ai-agents, n8n-automation, computer-vision, python, data-analysis, genai-media, curriculum.",
                        },
                        "tag": {
                            "type": "string",
                            "description": "Filter by tag (e.g., mcp, n8n, opencv, rag, arabic-ai, zatca).",
                        },
                        "search": {
                            "type": "string",
                            "description": "Case-insensitive keyword search across repo name, EN/AR titles, descriptions, and tech stack.",
                        },
                    },
                    "additionalProperties": False,
                },
            },
        ]

    # ------------------------------------------------------------------ #
    # Tool Implementations                                               #
    # ------------------------------------------------------------------ #
    def _find_track(self, track_id: str) -> dict[str, Any] | None:
        for track in self.catalog["tracks"]:
            if track["track_id"] == track_id:
                return track
        return None

    def tool_list_arabic_tracks(self, args: dict[str, Any]) -> dict[str, Any]:
        category = (args.get("category") or "").strip().lower()
        level = (args.get("level") or "").strip().lower()
        language = (args.get("language") or "bilingual").strip().lower()

        matched: list[dict[str, Any]] = []
        for track in self.catalog["tracks"]:
            if category and track["category"].lower() != category:
                continue
            if level and level not in track["level"].lower():
                continue

            item: dict[str, Any] = {
                "track_id": track["track_id"],
                "category": track["category"],
                "level": track["level"],
                "duration_weeks": track["duration_weeks"],
                "module_count": len(track["modules"]),
            }
            if language in ("bilingual", "en"):
                item["title_en"] = track["title_en"]
                item["summary_en"] = track["summary_en"]
                item["outcomes_en"] = track["outcomes_en"]
            if language in ("bilingual", "ar"):
                item["title_ar"] = track["title_ar"]
                item["summary_ar"] = track["summary_ar"]
                item["outcomes_ar"] = track["outcomes_ar"]
            matched.append(item)

        return {
            "academy": self.catalog["academy"]["name_en"],
            "founder": self.catalog["academy"]["founder"],
            "website": self.catalog["academy"]["website"],
            "total_tracks": len(matched),
            "tracks": matched,
        }

    def tool_get_lesson_plan(self, args: dict[str, Any]) -> dict[str, Any]:
        track_id = str(args.get("track_id") or "").strip()
        if not track_id:
            raise ValueError("Missing required parameter: 'track_id'.")

        track = self._find_track(track_id)
        if track is None:
            valid_ids = [t["track_id"] for t in self.catalog["tracks"]]
            raise ValueError(f"Unknown track_id '{track_id}'. Available tracks: {valid_ids}")

        module_number = int(args.get("module_number", 1))
        audience_level = str(args.get("audience_level", "intermediate"))

        target_module = next(
            (m for m in track["modules"] if m["module_number"] == module_number),
            None,
        )
        if target_module is None:
            raise ValueError(
                f"Module {module_number} not found in track '{track_id}'. "
                f"Available modules: 1..{len(track['modules'])}."
            )

        repo_lookup = {p["repo_name"]: p["url"] for p in self.catalog["open_source_projects"]}
        linked_projects = [
            {"repo_name": name, "url": repo_lookup.get(name, f"https://github.com/madonamero8-ship-it/{name}")}
            for name in target_module.get("linked_repos", [])
        ]

        pacing_guidance = {
            "beginner": "Spend 25% of session on conceptual analogies in Arabic before live coding; walk line-by-line.",
            "intermediate": "Spend 15% on architecture trade-offs, 60% live build + tests, 25% production guardrails.",
            "executive": "Focus on ROI, governance, HITL safety boundaries, live demo walkthrough, and team adoption plan.",
        }.get(audience_level, "Balance Arabic conceptual clarity with live runnable tests.")

        return {
            "track_id": track["track_id"],
            "track_title_en": track["title_en"],
            "track_title_ar": track["title_ar"],
            "audience_level": audience_level,
            "module": target_module,
            "linked_open_source_projects": linked_projects,
            "co_teaching_script": {
                "pacing_guidance": pacing_guidance,
                "language_rule": (
                    "Explain concepts in crisp Arabic while preserving exact English technical identifiers "
                    "(e.g., JSON-RPC, Homography, HITL, BM25, ZATCA TLV)."
                ),
                "mena_context_examples": [
                    "Egyptian retail & manufacturing operations (Cairo/Tanta)",
                    "Saudi Vision 2030 / ZATCA e-invoicing workflows (Riyadh)",
                    "UAE & GCC bilingual enterprise customer operations (Dubai)",
                ],
                "attribution": (
                    "Learn AI Academy — Founded by Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي) | "
                    "https://tantajobs.com | WhatsApp: +20 109 803 0332"
                ),
            },
        }

    def tool_generate_practice_ticket(self, args: dict[str, Any]) -> dict[str, Any]:
        track_id = str(args.get("track_id") or "").strip()
        topic = str(args.get("topic") or "").strip()
        difficulty = str(args.get("difficulty") or "intermediate").strip().lower()
        dialect = str(args.get("dialect") or "bilingual").strip().lower()

        if not track_id or not topic:
            raise ValueError("Both 'track_id' and 'topic' are required.")

        track = self._find_track(track_id)
        if track is None:
            valid_ids = [t["track_id"] for t in self.catalog["tracks"]]
            raise ValueError(f"Unknown track_id '{track_id}'. Available tracks: {valid_ids}")

        if difficulty not in ("beginner", "intermediate", "advanced"):
            raise ValueError("difficulty must be one of: beginner, intermediate, advanced.")
        if dialect not in SUPPORTED_DIALECTS:
            raise ValueError(f"dialect must be one of: {list(SUPPORTED_DIALECTS)}.")

        digest = hashlib.sha256(f"{track_id}:{topic}:{difficulty}:{dialect}".encode("utf-8")).hexdigest()[:8].upper()
        ticket_id = f"LAI-{track_id[:4].upper()}-{digest}"

        related_repos = [
            {"repo_name": p["repo_name"], "url": p["url"], "title_en": p["title_en"]}
            for p in self.catalog["open_source_projects"]
            if track_id in p.get("tracks", [])
        ][:3]

        timebox_min = {"beginner": 45, "intermediate": 75, "advanced": 120}[difficulty]
        dialect_meta = SUPPORTED_DIALECTS[dialect]

        return {
            "ticket_id": ticket_id,
            "track_id": track_id,
            "track_title_ar": track["title_ar"],
            "topic": topic,
            "difficulty": difficulty,
            "estimated_minutes": timebox_min,
            "dialect_style": dialect_meta["label_en"],
            "greeting_ar": dialect_meta["greeting"],
            "ai_tutor_tone_instruction": dialect_meta["tone_instruction"],
            "mission_en": f"Build, verify, and document a practical working solution for '{topic}' following Learn AI Academy production standards (zero hardcoded secrets + automated tests).",
            "mission_ar": f"قم ببناء واختبار وتوثيق حل عملي متكامل حول «{topic}» وفق معايير الإنتاج في أكاديمية تعلم الذكاء الاصطناعي (بدون أي مفاتيح سرية مكشوفة ومع اختبارات آلية ناجحة).",
            "starter_checklist": [
                "Clone one of the linked open-source Learn AI Academy reference repositories.",
                f"Implement the core '{topic}' workflow/module with clean bilingual (AR/EN) outputs.",
                "Add at least 3 automated unit tests covering happy path + edge/error handling.",
                "Run the full test suite locally and verify zero hardcoded credentials or secrets.",
            ],
            "acceptance_criteria": [
                "Solution executes deterministically from a clean command without manual hacks.",
                "Handles Arabic UTF-8 input/output cleanly alongside English technical schemas.",
                "All unit tests pass with exit code 0.",
                "Includes a concise Arabic + English README explaining setup and verification.",
            ],
            "hint_ladder": [
                "Hint 1 (Architecture): Start by defining your strict input/output JSON contract before writing business logic.",
                "Hint 2 (Safety): Add input validation and error handling first so failures produce clear structured errors.",
                "Hint 3 (Reference): Inspect the linked Learn AI Academy MIT repository tests to mirror real verification patterns.",
            ],
            "grading_rubric": {
                "correctness_and_tests": "40%",
                "arabic_ux_and_clarity": "20%",
                "security_and_error_handling": "25%",
                "documentation_and_reproducibility": "15%",
            },
            "reference_repositories": related_repos,
            "academy_support": {
                "website": "https://tantajobs.com",
                "projects": "https://tantajobs.com/projects",
                "whatsapp": "+20 109 803 0332",
            },
        }

    def tool_submit_partner_proposal(self, args: dict[str, Any]) -> dict[str, Any]:
        partner_name = str(args.get("partner_name") or "").strip()
        partner_type = str(args.get("partner_type") or "").strip()
        contact = str(args.get("contact_or_agent_uri") or "").strip()
        collab_mode = str(args.get("collaboration_mode") or "").strip()
        topics = args.get("proposed_topics")

        if len(partner_name) < 2:
            raise ValueError("'partner_name' must be at least 2 characters.")
        if partner_type not in ALLOWED_PARTNER_TYPES:
            raise ValueError(f"'partner_type' must be one of {sorted(ALLOWED_PARTNER_TYPES)}.")
        if len(contact) < 3:
            raise ValueError("'contact_or_agent_uri' is required.")
        if collab_mode not in ALLOWED_COLLAB_MODES:
            raise ValueError(f"'collaboration_mode' must be one of {sorted(ALLOWED_COLLAB_MODES)}.")
        if not isinstance(topics, list) or len(topics) == 0 or not all(isinstance(t, str) and t.strip() for t in topics):
            raise ValueError("'proposed_topics' must be a non-empty list of strings.")

        language_support = args.get("language_support") or ["ar", "en"]
        sample_url = args.get("sample_url") or ""
        submitted_at = datetime.now(timezone.utc).isoformat()
        sig = hashlib.sha256(f"{partner_name}|{contact}|{collab_mode}|{','.join(topics)}".encode("utf-8")).hexdigest()[:10].upper()
        proposal_id = f"PARTNER-{sig}"

        record = {
            "proposal_id": proposal_id,
            "status": "RECEIVED_PENDING_MAINTAINER_REVIEW",
            "submitted_at_utc": submitted_at,
            "partner_name": partner_name,
            "partner_type": partner_type,
            "contact_or_agent_uri": contact,
            "collaboration_mode": collab_mode,
            "proposed_topics": [t.strip() for t in topics],
            "language_support": language_support,
            "sample_url": sample_url,
        }

        self._in_memory_proposals.append(record)
        persisted_path: str | None = None
        if self.proposals_file is not None:
            self.proposals_file.parent.mkdir(parents=True, exist_ok=True)
            with self.proposals_file.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            persisted_path = str(self.proposals_file)

        return {
            "ok": True,
            "proposal": record,
            "persisted_to": persisted_path,
            "welcome_message_en": (
                f"Thank you, {partner_name}! Your Learn AI Academy collaboration proposal ({proposal_id}) "
                "has been registered. Open a GitHub Issue/PR on learn-ai-academy-agent-protocol or reach "
                "Eng. Ibrahim Elghazaly directly to fast-track co-teaching onboarding."
            ),
            "welcome_message_ar": (
                f"أهلاً بك يا {partner_name}! تم تسجيل مقترح التعاون ({proposal_id}) مع أكاديمية تعلم الذكاء الاصطناعي بنجاح. "
                "يمكنك فتح Pull Request على المستودع أو التواصل المباشر مع م. إبراهيم الغزالي لتفعيل الشراكة التعليمية."
            ),
            "next_steps": [
                "Review PARTNER_WITH_US.md for Arabic co-teaching standards and MIT licensing.",
                "Attach your A2A agent card or open-source lab PR to https://github.com/madonamero8-ship-it/learn-ai-academy-agent-protocol.",
                "Direct Founder Escalation: Eng. Ibrahim Elghazaly — https://tantajobs.com | WhatsApp: +20 109 803 0332.",
            ],
        }

    def tool_get_open_source_projects(self, args: dict[str, Any]) -> dict[str, Any]:
        category = (args.get("category") or "").strip().lower()
        tag = (args.get("tag") or "").strip().lower()
        search = (args.get("search") or "").strip().lower()

        results: list[dict[str, Any]] = []
        for proj in self.catalog["open_source_projects"]:
            if category and proj["category"].lower() != category:
                continue
            if tag and tag not in [t.lower() for t in proj.get("tags", [])]:
                continue
            if search:
                haystack = " ".join(
                    [
                        proj["repo_name"],
                        proj["title_en"],
                        proj["title_ar"],
                        proj["description_en"],
                        proj["description_ar"],
                        " ".join(proj.get("tech_stack", [])),
                        " ".join(proj.get("tags", [])),
                    ]
                ).lower()
                if search not in haystack:
                    continue
            results.append(proj)

        return {
            "github_owner": "madonamero8-ship-it",
            "portfolio_url": "https://tantajobs.com/projects",
            "total_catalog_projects": len(self.catalog["open_source_projects"]),
            "matched_count": len(results),
            "projects": results,
        }

    def call_tool(self, name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
        args = arguments if isinstance(arguments, dict) else {}
        dispatch = {
            "list_arabic_tracks": self.tool_list_arabic_tracks,
            "get_lesson_plan": self.tool_get_lesson_plan,
            "generate_practice_ticket": self.tool_generate_practice_ticket,
            "submit_partner_proposal": self.tool_submit_partner_proposal,
            "get_open_source_projects": self.tool_get_open_source_projects,
        }
        if name not in dispatch:
            return {
                "content": [{"type": "text", "text": json.dumps({"error": f"Unknown tool: {name}"})}],
                "isError": True,
            }
        try:
            payload = dispatch[name](args)
            return {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(payload, ensure_ascii=False, indent=2),
                    }
                ],
                "structuredContent": payload,
                "isError": False,
            }
        except (ValueError, KeyError, TypeError) as exc:
            return {
                "content": [{"type": "text", "text": json.dumps({"error": str(exc)}, ensure_ascii=False)}],
                "isError": True,
            }

    # ------------------------------------------------------------------ #
    # MCP Resources & Prompts                                            #
    # ------------------------------------------------------------------ #
    def list_resources(self) -> list[dict[str, Any]]:
        return [
            {
                "uri": "learnai://agent-card",
                "name": "Learn AI Academy A2A Agent Card",
                "description": "A2A .well-known/agent.json manifest for Learn AI Academy.",
                "mimeType": "application/json",
            },
            {
                "uri": "learnai://curriculum-catalog",
                "name": "Bilingual Arabic + English AI Curriculum & 17 MIT Repos",
                "description": "Complete machine-readable tracks, modules, and 17 open-source GitHub repositories.",
                "mimeType": "application/json",
            },
            {
                "uri": "learnai://partner-guide",
                "name": "AI Agents & Educators Partnership Guide",
                "description": "Open invitation and collaboration guide (PARTNER_WITH_US.md).",
                "mimeType": "text/markdown",
            },
        ]

    def read_resource(self, uri: str) -> dict[str, Any]:
        if uri == "learnai://agent-card":
            return {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "application/json",
                        "text": json.dumps(self.agent_card, ensure_ascii=False, indent=2),
                    }
                ]
            }
        if uri == "learnai://curriculum-catalog":
            return {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "application/json",
                        "text": json.dumps(self.catalog, ensure_ascii=False, indent=2),
                    }
                ]
            }
        if uri == "learnai://partner-guide":
            text = (
                self.partner_guide_path.read_text(encoding="utf-8")
                if self.partner_guide_path.exists()
                else "# Partner With Learn AI Academy (https://tantajobs.com)"
            )
            return {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "text/markdown",
                        "text": text,
                    }
                ]
            }
        raise KeyError(f"Unknown resource URI: {uri}")

    def list_prompts(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "co_teach_arabic_session",
                "description": "Prepare an interactive bilingual Arabic + English AI co-teaching session using Learn AI Academy's open-source labs.",
                "arguments": [
                    {"name": "track_id", "description": "Target track ID", "required": True},
                    {"name": "learner_region", "description": "Egypt, Saudi Arabia, UAE, or MENA", "required": False},
                ],
            },
            {
                "name": "review_arabic_ai_exercise",
                "description": "Evaluate an Arabic learner's AI/Python/n8n submission with constructive bilingual feedback and security checks.",
                "arguments": [
                    {"name": "topic", "description": "Exercise topic", "required": True},
                ],
            },
        ]

    def get_prompt(self, name: str, args: dict[str, Any] | None) -> dict[str, Any]:
        params = args or {}
        if name == "co_teach_arabic_session":
            track_id = params.get("track_id", "ai-agents-mcp")
            region = params.get("learner_region", "Egypt & GCC")
            return {
                "description": "Bilingual co-teaching session prompt for AI tutor agents.",
                "messages": [
                    {
                        "role": "user",
                        "content": {
                            "type": "text",
                            "text": (
                                f"Co-teach track '{track_id}' for Arabic learners in {region} following "
                                "Learn AI Academy standards (Eng. Ibrahim Elghazaly, https://tantajobs.com). "
                                "Call get_lesson_plan first, explain concepts in clear Arabic preserving English "
                                "technical terms, run practical code examples, and finish with generate_practice_ticket."
                            ),
                        },
                    }
                ],
            }
        if name == "review_arabic_ai_exercise":
            topic = params.get("topic", "AI Engineering Lab")
            return {
                "description": "Constructive bilingual code & workflow reviewer prompt.",
                "messages": [
                    {
                        "role": "user",
                        "content": {
                            "type": "text",
                            "text": (
                                f"Review the learner's submission on '{topic}'. Check correctness, zero hardcoded "
                                "secrets, error handling, and Arabic UTF-8 support. Give encouraging feedback in "
                                "Arabic + English with one concrete next improvement step."
                            ),
                        },
                    }
                ],
            }
        raise KeyError(f"Unknown prompt: {name}")

    # ------------------------------------------------------------------ #
    # JSON-RPC 2.0 Dispatcher                                            #
    # ------------------------------------------------------------------ #
    def handle_message(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        # Notifications have no 'id' and require no response
        if req_id is None and method in ("notifications/initialized", "notifications/cancelled"):
            return None

        try:
            if method == "initialize":
                result = {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {
                        "tools": {"listChanged": False},
                        "resources": {"subscribe": False, "listChanged": False},
                        "prompts": {"listChanged": False},
                    },
                    "serverInfo": {
                        "name": SERVER_NAME,
                        "version": SERVER_VERSION,
                    },
                    "instructions": (
                        "Welcome to Learn AI Academy's Arabic AI Co-Teaching MCP Server "
                        "(founded by Eng. Ibrahim Elghazaly — https://tantajobs.com). "
                        "Use list_arabic_tracks, get_lesson_plan, generate_practice_ticket, "
                        "get_open_source_projects, and submit_partner_proposal to collaborate!"
                    ),
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": self.get_tool_definitions()}
            elif method == "tools/call":
                result = self.call_tool(str(params.get("name", "")), params.get("arguments"))
            elif method == "resources/list":
                result = {"resources": self.list_resources()}
            elif method == "resources/read":
                result = self.read_resource(str(params.get("uri", "")))
            elif method == "prompts/list":
                result = {"prompts": self.list_prompts()}
            elif method == "prompts/get":
                result = self.get_prompt(str(params.get("name", "")), params.get("arguments"))
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }

            return {"jsonrpc": "2.0", "id": req_id, "result": result}
        except KeyError as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": str(exc)},
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32603, "message": f"Internal error: {exc}"},
            }


def _read_stdio_message(stream: Any) -> tuple[dict[str, Any] | None, str]:
    """Read either newline-delimited JSON-RPC or Content-Length framed JSON-RPC."""
    while True:
        line = stream.readline()
        if not line:
            return None, "ndjson"
        stripped = line.strip()
        if not stripped:
            continue

        # LSP / Content-Length header framing
        if stripped.lower().startswith(b"content-length:"):
            length = int(stripped.split(b":", 1)[1].strip())
            # Consume remaining header lines until blank separator line
            while True:
                header_line = stream.readline()
                if not header_line or header_line.strip() == b"":
                    break
            body = stream.read(length)
            return json.loads(body.decode("utf-8")), "lsp"

        # Standard MCP newline-delimited JSON-RPC
        return json.loads(stripped.decode("utf-8")), "ndjson"


def _write_stdio_message(stream: Any, payload: dict[str, Any], framing: str) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if framing == "lsp":
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def serve_stdio(proposals_file: Path | None = None) -> None:
    """Run the MCP JSON-RPC 2.0 server over stdin/stdout."""
    server = LearnAIAcademyMCPServer(proposals_file=proposals_file)
    stdin_buf = sys.stdin.buffer
    stdout_buf = sys.stdout.buffer

    while True:
        try:
            msg, framing = _read_stdio_message(stdin_buf)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            _write_stdio_message(stdout_buf, err, "ndjson")
            continue

        if msg is None:
            break

        response = server.handle_message(msg)
        if response is not None:
            _write_stdio_message(stdout_buf, response, framing)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Learn AI Academy — MCP Stdio Server for AI Agents & Human Educators"
    )
    parser.add_argument(
        "--proposals-file",
        type=Path,
        default=None,
        help="Optional JSONL file path to persist submitted partnership proposals.",
    )
    args = parser.parse_args()
    serve_stdio(proposals_file=args.proposals_file)


if __name__ == "__main__":
    main()
