# AI Deep Research

> If you find this project helpful, please give it a star! :star:

Production-grade deep research for any AI coding tool. Install once, get Manus/GenSpark-quality research output from whatever tool your team already uses — Claude Code, Copilot, Cursor, Gemini CLI, Codex CLI, Windsurf, and more.

Works on **Windows**, **macOS**, and **Linux**. Output is a structured folder of validated data + a polished markdown report ready to share.

## How It Works

```mermaid
flowchart LR
    A["<b>1. /research</b><br/>Pick a topic"] --> B["<b>2. /research-deep</b><br/>AI searches the web"]
    B --> C["<b>3. /research-report</b><br/>Get a polished report"]
    B --> D["<b>4. /research-explain</b><br/>Plain-language briefing"]
    B --> E["<b>5. /research-visualize</b><br/>Visual diagrams"]

    style A fill:#4A90D9,color:#fff,stroke:none,rx:8
    style B fill:#7B61FF,color:#fff,stroke:none,rx:8
    style C fill:#2ECC71,color:#fff,stroke:none,rx:8
    style D fill:#E67E22,color:#fff,stroke:none,rx:8
    style E fill:#E74C3C,color:#fff,stroke:none,rx:8
```

**Five commands, three outputs.** The AI handles everything — building the outline, searching dozens of sources, structuring the data, validating completeness, and generating the outputs. Steps 3-5 run independently after deep research, so you can use any combination.

## Quick Start

```bash
git clone https://github.com/FrancyJGLisboa/ai-deep-research.git
cd ai-deep-research
python install.py
```

The installer auto-detects your tools and sets everything up. It also installs to `~/.agents/skills/` (the [universal cross-tool path](https://agentskills.io)) so any SKILL.md-compatible tool picks up the skills automatically. Then open your AI coding tool and run:

```
/research AI Agent Landscape 2025
```

## Supported Tools

| Tool | Skills | Web Search Agent | Notes |
|------|--------|-----------------|-------|
| **Claude Code** | `~/.claude/skills/` | Yes (parallel) | Full support |
| **OpenCode** | `~/.claude/skills/` | Yes (parallel) | Shares skills with Claude Code |
| **GitHub Copilot** (CLI & VS Code) | `~/.copilot/skills/` | Yes | Also reads `~/.agents/skills/` |
| **Cursor** | `~/.cursor/skills/` | Yes | Also reads `~/.agents/skills/` |
| **Gemini CLI** | `~/.gemini/skills/` | - | Also reads `~/.agents/skills/` |
| **Codex CLI** (OpenAI) | `~/.agents/skills/` | - | Universal path is its primary path |
| **Windsurf** | `~/.codeium/windsurf/skills/` | - | |
| **Roo Code** | `~/.roo/skills/` | - | Also reads `~/.agents/skills/` |
| **Cline** | `~/.cline/skills/` | - | Also reads `~/.agents/skills/` |
| **Kilo Code** | `~/.kilocode/skills/` | - | |
| *Any SKILL.md tool* | `~/.agents/skills/` | - | Universal cross-tool fallback |

The installer always writes to `~/.agents/skills/` in addition to tool-specific paths. This means any tool that follows the [Agent Skills](https://agentskills.io) open standard will discover the skills — even tools released after this installer was written.

## What You Get

Each research project produces a self-contained folder:

```
AI_Agent_Landscape_2025/
  ├── outline.yaml           # What to research (items + fields)
  ├── fields.yaml            # What to collect per item
  ├── results/               # One validated JSON per item
  │   ├── ChatGPT.json
  │   ├── Claude.json
  │   ├── Cursor.json
  │   └── ...
  ├── generate_report.py     # Re-runnable conversion script
  └── report.md              # Final report — ready to share
```

The `report.md` is a publication-ready markdown document with table of contents, anchor links, summary metrics, and detailed sections organized by category. Open it in any markdown viewer, VS Code, or paste into Google Docs/Notion.

## Commands

| Command | What it does |
|---------|-------------|
| `/research <topic>` | Generate research outline — items to research + fields to collect |
| `/research-deep` | AI searches the web for each item, writes provenance-tracked JSON |
| `/research-verify` | Verify low-confidence claims against primary sources |
| `/research-check` | Detect contradictions and inconsistencies across items |
| `/research-report` | Generate markdown report with confidence indicators and citations |
| `/research-explain` | Generate a plain-language executive briefing |
| `/research-visualize` | Generate Excalidraw diagrams from research data |
| `/research-add-items` | Add more items to an existing outline |
| `/research-add-fields` | Add more fields to collect |

## Example Walkthrough

> Researching **"AI Coding Tools 2025"**

### Step 1: Create outline
```
/research AI Coding Tools 2025
```
The AI generates a list of ~15-20 tools to research (Copilot, Cursor, Claude Code, Windsurf, etc.) and suggests what data to collect (pricing, model, features, benchmarks...). You review and adjust.

### Step 2: Deep research
```
/research-deep
```
The AI launches web search agents — one per item. Each agent searches GitHub, Reddit, Stack Overflow, official docs, arXiv, and more. Every field is written with a confidence score (1-5), source URLs, verification date, and the search queries that produced it.

### Step 3: Verify and check (optional but recommended)
```
/research-verify
/research-check
```
`/research-verify` goes back to primary sources for low-confidence claims — official docs, GitHub repos, published papers. `/research-check` scans across all items for contradictions (e.g., item A says "compatible with X" but X's data disagrees).

### Step 4: Generate report
```
/research-report
```
All JSON data is compiled into a single `report.md` with confidence indicators, source citations per field, and a research confidence summary. Low-confidence claims are flagged. Ready to share with your team.

## Use Cases

- **Technical Research**: Technology comparison, framework evaluation, tool selection
- **Market Research**: Competitor analysis, industry trends, product landscape
- **Academic Research**: Paper surveys, benchmark reviews, literature analysis
- **Due Diligence**: Company research, investment analysis, risk assessment

## Prerequisites

- **Python 3.8+**
- **pyyaml** (the installer will offer to install it)

## Uninstall

```bash
python install.py --uninstall
```

## Provenance & Trust

Every field in the research output carries metadata:

```json
{
  "vendor": "Microsoft / GitHub",
  "_meta": {
    "vendor": {
      "confidence": 5,
      "sources": ["https://github.com/features/copilot"],
      "verified": "2025-03-06",
      "queries": ["github copilot developer company"]
    }
  }
}
```

| Confidence | Meaning | Required evidence |
|------------|---------|-------------------|
| 5 | Verified against primary source | Official docs, repo, paper URL |
| 4 | Consistent across 2+ sources | 2+ independent URLs |
| 3 | Single reliable source | 1 URL (blog, maintainer comment) |
| 2 | Unverified / extrapolated | Source URL recommended |
| 1 | Guessed / inferred | Flagged in report |

The `/research-verify` step upgrades confidence by checking claims against primary sources. The `/research-check` step catches contradictions across items. Reports show confidence badges and cite sources per field.

## How It Works Across Platforms

The skills are **natural language instructions** in [SKILL.md format](https://agentskills.io) that any AI model can follow. The installer handles platform-specific paths and agent configuration.

On tools with parallel agent support (Claude Code, OpenCode), deep research runs items in concurrent batches. On others, items run one at a time — same quality output, just takes longer.

The web search agent is installed for tools that support dedicated agent files (Claude Code, OpenCode, Copilot, Cursor). For other tools, the skills instruct the AI to perform web searches directly.

## References

- Inspired by [RhinoInsight: Improving Deep Research through Control Mechanisms for Model Behavior and Context](https://arxiv.org/abs/2511.18743)

## License

MIT
