---
user-invocable: true
description: Summarize deep research results into markdown report, cover all fields, skip uncertain values.
---

# Research Report - Summary Report

## Trigger
`/research-report`

## Workflow

### Step 1: Locate Results Directory
Find `*/outline.yaml` in current working directory, read topic and output_dir config.

### Step 2: Scan Optional Summary Fields
Read all JSON results, extract fields suitable for TOC display (numeric, short metrics), e.g.:
- github_stars
- google_scholar_cites
- swe_bench_score
- user_scale
- valuation
- release_date

Also scan `_meta` objects for average confidence per item.

Ask the user:
- Which fields to display in TOC besides item name?
- Show them the available fields (based on actual fields found in JSON)
- Include confidence indicators in report? (default: yes)

### Step 3: Generate Python Conversion Script
Generate `generate_report.py` in `{topic}/` directory, script requirements:
- Read all JSON from output_dir
- Read fields.yaml to get field structure
- Cover all field values from each JSON
- Skip low-confidence fields (confidence <= 2) unless user opts to include them
- Generate markdown report format: Table of contents (with anchor links + user-selected summary fields + confidence badge) + Detailed content (by field category) + Source citations
- Save to `{topic}/report.md`

**TOC Format Requirements**:
- Must include every item
- Each item displays: number, name (anchor link), user-selected summary fields, confidence indicator
- Example: `1. [GitHub Copilot](#github-copilot) - Stars: 10k | Score: 85% | Confidence: 4.2/5`

#### Script Technical Requirements (Must Follow)

**1. JSON Structure Compatibility**
Support two JSON structures:
- Flat structure: Fields directly at top level `{"name": "xxx", "release_date": "xxx"}`
- Nested structure: Fields in category sub-dict `{"basic_info": {"name": "xxx"}, "technical_features": {...}}`

Field lookup order: Top level -> category mapping key -> Traverse all nested dicts

**2. Category Multi-language Mapping**
fields.yaml category names and JSON keys can be any combination (CN-CN, CN-EN, EN-CN, EN-EN). Must establish bidirectional mapping:
```python
CATEGORY_MAPPING = {
    "Basic Info": ["basic_info", "Basic Info"],
    "Technical Features": ["technical_features", "technical_characteristics", "Technical Features"],
    "Performance Metrics": ["performance_metrics", "performance", "Performance Metrics"],
    "Milestone Significance": ["milestone_significance", "milestones", "Milestone Significance"],
    "Business Info": ["business_info", "commercial_info", "Business Info"],
    "Competition & Ecosystem": ["competition_ecosystem", "competition", "Competition & Ecosystem"],
    "History": ["history", "History"],
    "Market Positioning": ["market_positioning", "market", "Market Positioning"],
}
```

**3. Complex Value Formatting**
- list of dicts (e.g., key_events, funding_history): Format each dict as one line, separate kv with ` | `
- Normal list: Short lists joined with comma, long lists displayed with line breaks
- Nested dict: Recursive formatting, display with semicolon or line breaks
- Long text strings (over 100 chars): Add line breaks `<br>` or use blockquote format for readability

**4. Extra Fields Collection**
Collect fields that exist in JSON but not defined in fields.yaml, put in "Other Info" category. Note to filter:
- Internal fields: `_source_file`, `_meta`, `_research_date`
- Nested structure top-level keys: `basic_info`, `technical_features` etc.

**5. Low-Confidence Handling (replaces old [uncertain] logic)**
Skip conditions:
- Field has confidence <= 2 in `_meta` (unless user opted to show all)
- Field value is None or empty string

For displayed fields with confidence <= 3, append a marker:
- confidence 3: ` [~]` (partially verified)
- confidence 2: ` [?]` (unverified — only shown if user opts in)
- confidence 1: ` [??]` (unreliable — only shown if user opts in)

**6. Source Citations**
At the bottom of each item's section, add a "Sources" subsection:
```markdown
**Sources**:
1. [source title or domain](url) — fields: field_a, field_b (confidence: 5)
2. [source title or domain](url) — fields: field_c (confidence: 4)
```

Aggregate source URLs from `_meta` across all fields for that item. Group fields by source URL. Only include URLs, skip empty sources.

**7. Confidence Summary**
At the top of the report, after the TOC, add:
```markdown
## Research Confidence Summary
- Average confidence across all items: X.X/5
- Fields at confidence 5 (primary source verified): N (XX%)
- Fields at confidence 4 (multi-source confirmed): N (XX%)
- Fields at confidence 3 (single source): N (XX%)
- Fields at confidence 2 or below (needs verification): N (XX%)
- Research date: YYYY-MM-DD
```

**8. Legacy JSON Support (backwards compatibility)**
If a JSON file has no `_meta` object (older format), fall back to the old behavior:
- Skip fields with values containing `[uncertain]`
- Skip fields listed in `uncertain` array
- Display without confidence badges or source citations
- Show a note: "This item was researched before provenance tracking was enabled"

### Step 4: Execute Script
Run `python {topic}/generate_report.py`

## Output
- `{topic}/generate_report.py` - Conversion script
- `{topic}/report.md` - Summary report with confidence indicators and source citations
