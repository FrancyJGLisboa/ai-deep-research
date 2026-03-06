---
user-invocable: true
description: Read research outline, launch independent agent for each item for deep research.
---

# Research Deep - Deep Research

## Trigger
`/research-deep`

## Workflow

### Step 1: Auto-locate Outline
Find `*/outline.yaml` file in current working directory, read items list, execution config (including items_per_agent).

### Step 2: Resume Check
- Check completed JSON files in output_dir
- Skip completed items

### Step 3: Batch Execution
- Batch by batch_size (need user approval before next batch)
- Each agent handles items_per_agent items
- For each item: launch a web search agent to research it. Use background/parallel execution if available, otherwise run sequentially.

**Parameter Retrieval**:
- `{topic}`: topic field from outline.yaml
- `{item_name}`: item's name field
- `{item_related_info}`: item's complete yaml content (name + category + description etc.)
- `{output_dir}`: execution.output_dir from outline.yaml (default: ./results)
- `{fields_path}`: absolute path to {topic}/fields.yaml
- `{output_path}`: absolute path to {output_dir}/{item_name_slug}.json (slugify item_name: replace spaces with _, remove special chars)
- `{YYYY-MM-DD}`: today's date in YYYY-MM-DD format

**Hard Constraint**: The following prompt must be strictly reproduced, only replacing variables in {xxx}, do not modify structure or wording.

**Prompt Template**:
```python
prompt = f"""## Task
Research {item_related_info}, output structured JSON to {output_path}

## Field Definitions
Read {fields_path} to get all field definitions

## Output Format — Provenance-Tracked JSON
For each field, provide the value AND a corresponding entry in the `_meta` object.

### Field values
Output field values according to fields.yaml definitions. All field values must be in English.

### The `_meta` object (REQUIRED for every field)
For every field you write, add a matching key in `_meta` with:
- `confidence`: integer 1-5
  - 5 = verified against primary source (official docs, repo, paper)
  - 4 = consistent across 2+ independent sources
  - 3 = single reliable source (official blog, maintainer comment)
  - 2 = single source of uncertain reliability, or extrapolated
  - 1 = guessed, inferred from indirect evidence, or commonly repeated but unverified
- `sources`: array of URLs where this specific field value was found (REQUIRED if confidence < 4, strongly recommended for all)
- `verified`: "{YYYY-MM-DD}" — today's date
- `queries`: array of 1-3 search queries that produced this information

### Top-level metadata
- `_research_date`: "{YYYY-MM-DD}"

### Example structure
```json
{{
  "basic_info": {{
    "name": "Example Tool",
    "vendor": "Example Corp",
    "release_status": "GA"
  }},
  "_meta": {{
    "name": {{
      "confidence": 5,
      "sources": ["https://example.com/docs"],
      "verified": "{YYYY-MM-DD}",
      "queries": ["example tool official site"]
    }},
    "vendor": {{
      "confidence": 4,
      "sources": ["https://example.com/about", "https://github.com/example/tool"],
      "verified": "{YYYY-MM-DD}",
      "queries": ["example tool company vendor"]
    }},
    "release_status": {{
      "confidence": 3,
      "sources": ["https://blog.example.com/launch"],
      "verified": "{YYYY-MM-DD}",
      "queries": ["example tool release status GA beta"]
    }}
  }},
  "_research_date": "{YYYY-MM-DD}"
}}
```

### Confidence calibration rules
- Do NOT default to high confidence. If you found it on one blog post, that's a 3, not a 5.
- If you're repeating knowledge from training data without web verification, that's a 2.
- If two sources disagree, use the more authoritative one and set confidence to 3 with both URLs.
- An empty `sources` array on a confidence 4-5 field will fail validation.

## Output Path
{output_path}

## Validation
After completing JSON output, run validation script to ensure complete field coverage and provenance:
python __SKILLS_DIR__/research/validate_json.py -f {fields_path} -j {output_path}
Task is complete only after validation passes.
"""
```

**One-shot Example** (assuming researching GitHub Copilot):
```
## Task
Research name: GitHub Copilot
category: International Product
description: Developed by Microsoft/GitHub, first mainstream AI coding assistant, ~40% market share, output structured JSON to /path/to/topic/results/GitHub_Copilot.json

## Field Definitions
Read /path/to/topic/fields.yaml to get all field definitions

## Output Format — Provenance-Tracked JSON
For each field, provide the value AND a corresponding entry in the `_meta` object.

### Field values
Output field values according to fields.yaml definitions. All field values must be in English.

### The `_meta` object (REQUIRED for every field)
For every field you write, add a matching key in `_meta` with:
- `confidence`: integer 1-5
  - 5 = verified against primary source (official docs, repo, paper)
  - 4 = consistent across 2+ independent sources
  - 3 = single reliable source (official blog, maintainer comment)
  - 2 = single source of uncertain reliability, or extrapolated
  - 1 = guessed, inferred from indirect evidence, or commonly repeated but unverified
- `sources`: array of URLs where this specific field value was found (REQUIRED if confidence < 4, strongly recommended for all)
- `verified`: "2025-03-06" — today's date
- `queries`: array of 1-3 search queries that produced this information

### Top-level metadata
- `_research_date`: "2025-03-06"

### Example structure
```json
{
  "basic_info": {
    "name": "GitHub Copilot",
    "vendor": "Microsoft / GitHub"
  },
  "_meta": {
    "name": {
      "confidence": 5,
      "sources": ["https://github.com/features/copilot"],
      "verified": "2025-03-06",
      "queries": ["github copilot official"]
    },
    "vendor": {
      "confidence": 5,
      "sources": ["https://github.com/features/copilot", "https://copilot.github.com"],
      "verified": "2025-03-06",
      "queries": ["github copilot developer company"]
    }
  },
  "_research_date": "2025-03-06"
}
```

### Confidence calibration rules
- Do NOT default to high confidence. If you found it on one blog post, that's a 3, not a 5.
- If you're repeating knowledge from training data without web verification, that's a 2.
- If two sources disagree, use the more authoritative one and set confidence to 3 with both URLs.
- An empty `sources` array on a confidence 4-5 field will fail validation.

## Output Path
/path/to/topic/results/GitHub_Copilot.json

## Validation
After completing JSON output, run validation script to ensure complete field coverage and provenance:
python ~/.claude/skills/research/validate_json.py -f /path/to/topic/fields.yaml -j /path/to/topic/results/GitHub_Copilot.json
Task is complete only after validation passes.
```

### Step 4: Wait and Monitor
- Wait for current batch to complete
- Launch next batch
- Display progress

### Step 5: Summary Report
After all complete, output:
- Completion count
- Per-item confidence summary (avg confidence, count of fields with confidence < 3)
- Fields most frequently low-confidence across items
- Output directory

## Agent Config
- Background/parallel execution: Preferred (use if available, sequential otherwise)
- Each agent writes its results directly to {output_path}
- Resume support: Yes (skip items that already have JSON output files)

## Follow-up Commands
- `/research-verify` - Verify low-confidence claims against primary sources
- `/research-check` - Cross-item consistency checks
- `/research-report` - Generate report with confidence indicators and citations
- `/research-explain` - Plain-language briefing with confidence signaling
- `/research-visualize` - Visual diagrams from research data
