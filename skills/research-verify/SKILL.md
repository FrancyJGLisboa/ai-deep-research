---
user-invocable: true
description: Verify research claims against primary sources. Reads completed JSON results, identifies low-confidence and high-impact fields, then attempts to verify each against official docs, repos, and papers.
---

# Research Verify - Primary Source Verification

## Trigger
`/research-verify`

## Purpose
Post-research verification pass that upgrades confidence scores by checking claims against primary sources. This is the step that turns "AI-gathered information" into "verified research."

## Workflow

### Step 1: Locate Results & Load Data
Find `*/outline.yaml` in current working directory. Read:
- All completed JSON files from output_dir
- fields.yaml for field structure

### Step 2: Triage — Identify What Needs Verification
Scan all JSON files and build a verification queue, prioritized by:

**Priority 1 — High-impact, low-confidence** (verify first):
- Fields with confidence <= 2
- Fields with confidence 3 that are marked as `required` in fields.yaml
- Fields where two or more items make claims about the same external entity

**Priority 2 — High-confidence but unsourced**:
- Fields with confidence 4-5 but empty `sources` array
- These may be correct but need provenance added

**Priority 3 — Spot-check high-confidence claims**:
- Randomly sample 10-15% of confidence-5 fields to verify the agent didn't over-rate
- Focus on fields where the value is a specific number, date, or technical claim

Display the triage summary to the user:
```
Verification Queue:
  Priority 1 (low confidence):     {count} fields across {n} items
  Priority 2 (unsourced):          {count} fields across {n} items
  Priority 3 (spot-check):         {count} fields across {n} items
  Total fields to verify:          {total}
  Estimated: ~{total * 2} web searches
```

Ask the user:
- Verify all priorities? Or just Priority 1?
- Any specific items or fields to focus on?
- Batch size for verification agents (default: 5 items per batch)

### Step 3: Verification Execution
For each field in the verification queue, launch a web search agent with the following prompt:

**Parameter Retrieval**:
- `{item_name}`: the research item's name
- `{field_name}`: the field being verified
- `{current_value}`: the current value in the JSON
- `{current_confidence}`: the current confidence score
- `{current_sources}`: the current source URLs (may be empty)
- `{YYYY-MM-DD}`: today's date

**Hard Constraint**: The following prompt must be strictly reproduced, only replacing variables in {xxx}.

**Prompt Template**:
```python
prompt = f"""## Verification Task
Verify a specific research claim against primary sources.

## Claim to Verify
Item: {item_name}
Field: {field_name}
Current value: {current_value}
Current confidence: {current_confidence}/5
Current sources: {current_sources}

## Verification Protocol
1. Go directly to PRIMARY sources first:
   - Official documentation / website of the subject
   - Official GitHub repository (README, docs/, releases)
   - Published papers (for academic claims)
   - Official announcements / changelogs
   - Authoritative API references

2. DO NOT rely on blog posts, tutorials, or secondary reporting for verification.
   These can supplement but cannot verify.

3. Check the SPECIFIC claim, not just the topic. If the claim is "supports SKILL.md format",
   find evidence of SKILL.md specifically, not just "has a skills system."

4. If the primary source CONTRADICTS the claim, note the correct value.

5. If the primary source is SILENT on this claim (neither confirms nor denies),
   that's important — note it as unverifiable from primary sources.

## Output Format
Return ONLY a JSON object (no other text):
```json
{{
  "item": "{item_name}",
  "field": "{field_name}",
  "original_value": "{current_value}",
  "verified_value": "<corrected value if different, otherwise same as original>",
  "value_changed": <true/false>,
  "new_confidence": <1-5>,
  "sources": ["<primary source URL 1>", "<primary source URL 2>"],
  "verification_notes": "<what you found, any caveats>",
  "verified": "{YYYY-MM-DD}",
  "queries": ["<search queries used>"]
}}
```

## Confidence After Verification
- 5: Confirmed by official docs, README, or published paper with direct quote
- 4: Confirmed by 2+ independent reliable sources
- 3: Partially confirmed — source exists but doesn't fully support the claim
- 2: Cannot confirm — primary source silent, only secondary sources support it
- 1: Contradicted — primary source says something different
"""
```

Run verification agents in parallel (background) where available, otherwise sequentially.
Group by item to minimize redundant searches (verify all fields for item X together).

### Step 4: Apply Verification Results
For each verification result:

1. **Value changed** → Update the field value in the JSON
2. **Confidence upgraded** → Update `_meta.{field}.confidence`
3. **New sources found** → Append to `_meta.{field}.sources`
4. **Verification date** → Update `_meta.{field}.verified`
5. **Queries** → Append new queries to `_meta.{field}.queries`

Write updated JSON files back to the same paths.

### Step 5: Verification Report
Generate `{topic}/verification-report.md`:

```markdown
# Verification Report — {topic}

**Date**: {YYYY-MM-DD}
**Items verified**: {n}/{total}
**Fields verified**: {count}

## Summary
- Confirmed as-is: {count} fields ({pct}%)
- Corrected: {count} fields ({pct}%)
- Confidence upgraded: {count} fields
- Confidence downgraded: {count} fields
- Unverifiable from primary sources: {count} fields

## Corrections Made
| Item | Field | Original | Corrected | New Confidence | Source |
|------|-------|----------|-----------|----------------|--------|
| ... | ... | ... | ... | .../5 | [link] |

## Confidence Changes
| Item | Field | Before | After | Reason |
|------|-------|--------|-------|--------|
| ... | ... | .../5 | .../5 | ... |

## Still Unverified (Needs Human Review)
| Item | Field | Value | Confidence | Why |
|------|-------|-------|------------|-----|
| ... | ... | ... | .../5 | No primary source found |
```

### Step 6: Re-run Validation
```
python __SKILLS_DIR__/research/validate_json.py -f {fields_path} -d {output_dir}
```

Display updated confidence statistics and compare before/after.

## Output
```
{topic}/
├── results/*.json               # Updated with verified data
└── verification-report.md       # What changed and what couldn't be verified
```

## Follow-up Commands
- `/research-check` - Run cross-item consistency checks
- `/research-report` - Generate report (now with higher confidence data)
