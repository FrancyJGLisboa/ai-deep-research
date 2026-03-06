---
user-invocable: true
description: Cross-item consistency checks. Loads all research JSON results and detects contradictions, impossible values, and claims that reference other items incorrectly.
---

# Research Check - Cross-Item Consistency

## Trigger
`/research-check`

## Purpose
Detect contradictions and inconsistencies across research items that individual agents cannot catch because each agent only sees one item. This skill looks at the full dataset and finds where items disagree about shared facts.

## Workflow

### Step 1: Load All Data
Find `*/outline.yaml` in current working directory. Read:
- All completed JSON files from output_dir
- fields.yaml for field structure and categories

Load every JSON into memory as a single dataset.

### Step 2: Run Consistency Checks
Execute the following checks systematically. For each issue found, record it with severity (ERROR / WARNING / INFO).

#### Check 1: Cross-Reference Contradictions
When item A makes a claim that involves item B (or a shared entity), verify that item B's data agrees.

**How to detect**: Scan all field values for mentions of other item names in the dataset. When item A's field mentions item B, check if item B's own fields are consistent with what A claims.

Examples:
- Item A says "acquired by Company X in 2024" but Item X says acquisition was in 2023
- Item A says "uses the same model as Item B" but Item B lists a different model
- Item A says "compatible with Tool X" but Tool X's compatibility list doesn't include A

**Severity**: ERROR if factual claim directly contradicts, WARNING if ambiguous.

#### Check 2: Numerical Consistency
For numeric fields across items, check for:
- **Impossible values**: Market share percentages across items in same category sum > 100%
- **Order violations**: If item A claims to be "#1 in category" but item B has higher metrics
- **Unit mismatches**: One item reports in millions, another in billions for same metric type
- **Outliers**: Values that are 10x or more different from the median for that field

**Severity**: ERROR for mathematical impossibilities, WARNING for suspicious outliers.

#### Check 3: Temporal Consistency
- Release dates, founding dates, acquisition dates should be consistent when mentioned across items
- "Latest version" claims should be compared — if two items cite different "latest" dates for the same entity
- Event sequences: if A says "B was released before C" but C's date is earlier

**Severity**: ERROR for direct contradictions, WARNING for suspicious sequences.

#### Check 4: Categorical Consistency
- If items share a category label, do they actually belong together?
- If two items claim the same unique attribute (e.g., "only tool that supports X"), flag the conflict
- License claims: if item A says "MIT licensed" but item B (referencing A) says "Apache 2.0"

**Severity**: ERROR for mutually exclusive claims, WARNING for ambiguities.

#### Check 5: Source Agreement
- If two items cite the same URL as a source, do they extract the same facts from it?
- If the same fact appears in multiple items, do they agree on the value?
- Flag cases where the same source URL appears with contradictory claims across items

**Severity**: WARNING for disagreements from same source.

#### Check 6: Confidence Calibration Across Items
- If the same type of field (e.g., "release_date") has confidence 5 in one item and confidence 2 in a similar item, check if the discrepancy is justified
- Flag fields where one agent rated confidence much higher than others for equivalent evidence

**Severity**: INFO for calibration discrepancies.

### Step 3: Generate Consistency Report
Write `{topic}/consistency-report.md`:

```markdown
# Cross-Item Consistency Report — {topic}

**Date**: {YYYY-MM-DD}
**Items analyzed**: {n}
**Total fields checked**: {count}

## Summary
| Severity | Count |
|----------|-------|
| ERROR    | {n}   |
| WARNING  | {n}   |
| INFO     | {n}   |

## Errors (Must Fix)

### [E001] {Short description}
- **Items involved**: {item_a}, {item_b}
- **Field**: {field_name}
- **Contradiction**: {item_a} says "{value_a}" but {item_b} says "{value_b}"
- **Sources**: {item_a} cites {url_a}, {item_b} cites {url_b}
- **Suggested resolution**: {which is likely correct and why}

### [E002] ...

## Warnings (Should Review)

### [W001] {Short description}
- **Items involved**: ...
- **Details**: ...
- **Risk**: {what could go wrong if this is wrong}

## Info (Calibration Notes)

### [I001] {Short description}
- **Details**: ...

## Consistency Matrix
For key shared fields, show agreement across items:

| Field | {item_1} | {item_2} | {item_3} | Consistent? |
|-------|----------|----------|----------|-------------|
| {field} | {value} | {value} | {value} | Yes/No |

## Recommended Actions
1. {action_1} — fixes E001, E002
2. {action_2} — resolves W001
...
```

### Step 4: Interactive Resolution (Optional)
Ask the user if they want to resolve issues now:

For each ERROR:
1. Display the contradiction with both sources
2. Ask the user which value is correct (or offer to web-search for resolution)
3. If user picks a value, update the JSON and its `_meta`:
   - Set confidence based on resolution method (user judgment = 4, re-verified = 5)
   - Add note in `_meta.{field}.queries`: `["cross-item consistency resolution"]`
   - Update `_meta.{field}.verified` to today's date

For WARNINGs: display and let user decide whether to investigate further.

### Step 5: Re-run Validation
After any fixes:
```
python __SKILLS_DIR__/research/validate_json.py -f {fields_path} -d {output_dir}
```

## Output
```
{topic}/
├── results/*.json               # Updated if user resolved issues
└── consistency-report.md        # Full consistency analysis
```

## Follow-up Commands
- `/research-verify` - Run primary source verification (targets different issues)
- `/research-report` - Generate report (now with consistent data)
