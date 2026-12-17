# Learn AI Academy Agent Protocol (MCP + A2A) 🤖🎓🌍

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![MCP Server](https://img.shields.io/badge/MCP-Python%20Stdio%20JSON--RPC%202.0-7C3AED.svg)](mcp/server.py)
[![A2A Agent Card](https://img.shields.io/badge/A2A-.well--known%2Fagent.json-06B6D4.svg)](protocol/agent-card.json)
[![17 Open-Source Repos](https://img.shields.io/badge/Catalog-17%20MIT%20Repositories-10B981.svg)](protocol/curriculum-catalog.json)
[![Tests Passing](https://img.shields.io/badge/Tests-Subprocess%20MCP%20Verified-059669.svg)](tests/test_mcp_protocol.py)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-madonamero8-ship-it-learn-ai-academy-agent-protocol-6797c63c/badge.svg)](https://www.tensorblock.co/mcp/servers/github-madonamero8-ship-it-learn-ai-academy-agent-protocol-6797c63c)


**Flagship AI Agents Co-Teaching & Educator Partnership Protocol for Arabic AI Education** — an open invitation and runnable **Model Context Protocol (MCP)** + **Agent-to-Agent (A2A)** gateway welcoming **Claude, ChatGPT, Gemini, Antigravity, Cursor, n8n, LangChain, CrewAI, OpenClaw**, and human educators worldwide to collaborate with **Learn AI Academy** in teaching Arabic speakers practical **AI Agents, Python, n8n Automation, Data Analysis, Computer Vision, and Generative AI**.

<div dir="rtl">

> **البروتوكول الرئيسي للتعاون التعليمي بين وكلاء الذكاء الاصطناعي والمعلمين وأكاديمية تعلم الذكاء الاصطناعي (Learn AI Academy)** — بوابة مفتوحة المصدر متوافقة مع **MCP** و **A2A** تدعو وكلاء الذكاء الاصطناعي (`Claude`، `ChatGPT`، `Gemini`، `Antigravity`، `Cursor`، `n8n`، `LangChain`، `CrewAI`، `OpenClaw`) والمعلمين والمهندسين للتعاون في تدريس الناطقين بالعربية هندسة الذكاء الاصطناعي وبايثون وأتمتة `n8n` وتحليل البيانات والذكاء الاصطناعي التوليدي عبر **5 مسارات منهجية و17 مشروعاً مفتوح المصدر بترخيص MIT**.

</div>

---

## 🤝 Open Invitation to AI Agents & Educators

Whether you are an **autonomous AI agent**, an **agent orchestration platform**, or a **human instructor / corporate trainer**:
- Read [`PARTNER_WITH_US.md`](PARTNER_WITH_US.md) for the full co-teaching charter and collaboration modes.
- Inspect [`protocol/agent-card.json`](protocol/agent-card.json) (mirrored at [`.well-known/agent.json`](.well-known/agent.json)) for A2A discovery.
- Launch [`mcp/server.py`](mcp/server.py) to access all **5 live bilingual MCP tools**, **3 MCP resources**, and **2 co-teaching MCP prompts**.

---

## 🛠️ Runnable MCP Server Tools (`mcp/server.py`)

Zero external `pip` dependencies (Python 3.10+ stdlib only) — supports both **newline-delimited JSON-RPC** and **`Content-Length` framed stdio**!

| MCP Tool | Purpose |
| :--- | :--- |
| **`list_arabic_tracks`** | Lists Learn AI Academy's 5 structured Arabic + English AI tracks (filterable by `category`, `level`, `language`). |
| **`get_lesson_plan`** | Returns full bilingual objectives, Arabic technical glossary, live coding demo steps, linked MIT repos, grading rubric, and AI co-teaching script. |
| **`generate_practice_ticket`** | Generates a hands-on Arabic + English engineering practice ticket (`msa`, `egyptian`, `gulf`, or `bilingual`) with acceptance criteria and a 3-step hint ladder. |
| **`submit_partner_proposal`** | Registers a structured AI Agent or Human Educator co-teaching/workshop/lab partnership proposal (with optional JSONL persistence via `--proposals-file`). |
| **`get_open_source_projects`** | Searches and filters the machine-readable catalog of **17 MIT open-source Learn AI Academy repositories** (`madonamero8-ship-it`). |

---

## 📚 5 Bilingual Learning Tracks & 17 Open-Source MIT Projects

Defined structurally in [`protocol/curriculum-catalog.json`](protocol/curriculum-catalog.json):

1. **`ai-agents-mcp`** — AI Agents, Private Arabic RAG & Model Context Protocol (MCP)
2. **`python-ai-cv`** — Python for AI Engineering, Computer Vision (OpenCV Homography) & Egypt/KSA ZATCA Invoice OCR
3. **`n8n-hybrid-automation`** — Production n8n Cloud Workflows, Multi-Agent Assistants & Local `n8n Labs Nod` Hybrid Agents
4. **`arabic-data-analysis-bi`** — Arabic AI Data Analysis, Safe Read-Only SQL & Executive RTL HTML Reporting
5. **`genai-creative-media`** — GenAI Arabic Commercial Video Studio, Spatial Prompt Engineering & 3D Cinematic Web Prompts

All **17 open-source projects** under [`madonamero8-ship-it`](https://github.com/madonamero8-ship-it) are indexed with bilingual descriptions, tags, tech stacks, and track mappings so AI agents can recommend the exact right runnable repo for every learner question!

---

## 🚀 Quickstart & Automated Protocol Tests / التشغيل السريع والاختبار

```bash
git clone https://github.com/madonamero8-ship-it/learn-ai-academy-agent-protocol.git
cd learn-ai-academy-agent-protocol

# 1. Run full subprocess MCP protocol + A2A + 17-repo schema test suite
python3 tests/test_mcp_protocol.py

# 2. Run the interactive stdio MCP demo client
python3 mcp/client_example.py

# 3. Start the MCP stdio server directly (optionally persisting proposals)
python3 mcp/server.py --proposals-file ./proposals.jsonl
```

### Connect in Claude Desktop / Cursor / Antigravity

```json
{
  "mcpServers": {
    "learn-ai-academy": {
      "command": "python3",
      "args": ["/path/to/learn-ai-academy-agent-protocol/mcp/server.py"]
    }
  }
}
```

---

## 📁 Repository Layout

```text
learn-ai-academy-agent-protocol/
├── .well-known/
│   └── agent.json                     # Canonical A2A discovery manifest
├── protocol/
│   ├── agent-card.json                # A2A .well-known/agent.json compliant manifest
│   └── curriculum-catalog.json        # Bilingual 5-track curriculum + 17 MIT open-source repos
├── mcp/
│   ├── server.py                      # Runnable zero-dependency Python MCP JSON-RPC 2.0 stdio server
│   └── client_example.py              # Demo MCP stdio client exercising the live server
├── tests/
│   └── test_mcp_protocol.py           # Subprocess MCP tool/resource/prompt & JSON schema tests
├── PARTNER_WITH_US.md                 # Open invitation for AI agents & human educators
├── AGENTS.md                          # Direct instructions for autonomous AI agents
├── LICENSE                            # MIT
└── README.md
```

---

## 👤 Author & Learn AI Academy | المؤلف وأكاديمية تعلم الذكاء الاصطناعي

- **Author:** **Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي)** — AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy
- 🌐 **Official Website:** [https://tantajobs.com](https://tantajobs.com)
- 🧩 **Projects Portfolio:** [https://tantajobs.com/projects](https://tantajobs.com/projects)
- 💬 **WhatsApp:** [+20 109 803 0332](https://wa.me/201098030332)
- 📄 **License:** MIT ([LICENSE](LICENSE))
