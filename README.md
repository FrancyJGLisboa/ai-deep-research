# AI Deep Research

> If you find this project helpful, please give it a star! :star:

Production-grade deep research for any AI coding tool. Install once, get Manus/GenSpark-quality research output from whatever tool your team already uses — Claude Code, Copilot, Cursor, or OpenCode.

Works on **Windows**, **macOS**, and **Linux**. Output is a structured folder of validated data + a polished markdown report ready to share.

## How It Works

```mermaid
flowchart LR
    A["<b>1. /research</b><br/>Pick a topic"] --> B["<b>2. /research-deep</b><br/>AI searches the web"]
    B --> C["<b>3. /research-report</b><br/>Get a polished report"]

    style A fill:#4A90D9,color:#fff,stroke:none,rx:8
    style B fill:#7B61FF,color:#fff,stroke:none,rx:8
    style C fill:#2ECC71,color:#fff,stroke:none,rx:8
```

**That's it.** Three commands. The AI handles everything else — building the outline, searching dozens of sources, structuring the data, validating completeness, and generating the final report.

## Quick Start

```bash
git clone https://github.com/FrancyJGLisboa/ai-deep-research.git
cd ai-deep-research
python install.py
```

The installer auto-detects your tools and sets everything up. Then open your AI coding tool and run:

```
/research AI Agent Landscape 2025
```

## Supported Tools

| Tool | Status |
|------|--------|
| **Claude Code** | Fully supported (parallel agents) |
| **OpenCode** | Fully supported (parallel agents) |
| **GitHub Copilot** (CLI & VS Code) | Supported |
| **Cursor** | Supported |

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
| `/research-deep` | AI searches the web for each item, writes validated JSON |
| `/research-report` | Generate polished markdown report from the JSON data |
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
The AI launches web search agents — one per item. Each agent searches GitHub, Reddit, Stack Overflow, official docs, arXiv, and more. Results are validated against your field definitions. This can take minutes to hours depending on scope.

### Step 3: Generate report
```
/research-report
```
All JSON data is compiled into a single `report.md` with table of contents, per-item sections, and formatted data. Ready to share with your team.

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

## How It Works Across Platforms

The skills are **natural language instructions** that any AI model can follow. The installer handles platform-specific paths and agent configuration:

| | Claude Code | Copilot | Cursor | OpenCode |
|---|---|---|---|---|
| **Parallel agents** | Yes | Sequential | Sequential | Yes |
| **Skills path** | `~/.claude/skills/` | `~/.copilot/skills/` | `~/.cursor/skills/` | `~/.claude/skills/` |
| **Agent path** | `~/.claude/agents/` | `~/.copilot/agents/` | `~/.cursor/agents/` | `~/.config/opencode/agents/` |

On tools with parallel agent support, deep research runs items in concurrent batches. On others, items run one at a time — same quality output, just takes longer.

## References

- Inspired by [RhinoInsight: Improving Deep Research through Control Mechanisms for Model Behavior and Context](https://arxiv.org/abs/2511.18743)

## License

MIT
