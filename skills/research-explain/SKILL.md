---
user-invocable: true
description: Transform deep research results into plain-language executive briefings accessible to non-specialists. Explains complex findings using analogies, clear framing, and "so what?" analysis.
---

# Research Explain - Plain Language Summary

## Trigger
`/research-explain`

## Purpose
Transform dense, expert-level research JSON into accessible, plain-language summaries that a non-specialist can understand. The output should feel like a smart colleague explaining the research over coffee — not a textbook.

## Workflow

### Step 1: Locate Results
Find `*/outline.yaml` in current working directory. Read topic, items list, and output_dir.

### Step 2: Read All Results
- Read all completed JSON files from output_dir
- Read fields.yaml for field structure context
- Read `_meta` objects for confidence scores per field
- Build a mental model of the full research landscape
- Note which findings are high-confidence (4-5) vs. tentative (1-3)

### Step 3: Choose Audience & Format
Ask the user:

**Audience** (who is this for?):
- **Executive** — C-suite/leadership: focus on strategic implications, revenue opportunities, and competitive positioning. 1-2 pages max.
- **New team member** — Someone joining the team: focus on "what do these connections actually mean?" with concrete examples. Can be longer.
- **External stakeholder** — Client, investor, or partner: focus on market opportunity, key risks, and actionable insights. Professional but accessible.
- **General audience** — Journalist, blog post, or public communication: maximum simplicity, strong analogies, no jargon.

**Scope**:
- **Full overview** — Cover all items at summary level
- **Top findings only** — Focus on the 5-7 strongest/most important items
- **Custom selection** — Let user pick which items to include

### Step 4: Generate Plain Language Summary
Write the summary directly as markdown to `{topic}/explain.md`.

**Hard Constraints — Writing Rules**:

1. **No jargon without explanation.** Every technical term gets a plain-English parenthetical on first use. Example: "agrivoltaics (solar panels installed above crops on the same farmland)"

0. **Signal confidence to the reader.** When a finding rests on high-confidence data (4-5 in `_meta`), state it as fact. When it rests on low-confidence data (1-3), use hedging language: "reports suggest," "according to one source," "this could not be independently verified." Never present a confidence-2 claim with the same authority as a confidence-5 claim. If a key insight depends mostly on low-confidence fields, say so explicitly: "This finding should be treated as preliminary."

2. **Lead with "so what?"** Every section starts with why it matters, not what it is. Bad: "Carbon markets involve trading emissions permits." Good: "Companies that pollute must now pay for it — and farms can earn money by capturing carbon."

3. **Use concrete analogies.** Abstract concepts need anchoring. Example: "The price transmission from natural gas to fertilizer to crop costs works like a supply chain of dominoes — when gas prices spike, each domino falls in sequence over 4-12 months until grocery prices feel the impact."

4. **Quantify impact in human terms.** Don't just say "$91.3B market" — say "a market roughly the size of the global video game industry."

5. **Use the "dinner test."** Would this explanation work at a dinner party? If not, simplify further.

6. **Active voice, short sentences.** Maximum 25 words per sentence. Break long explanations into numbered steps.

7. **Group by insight, not by field category.** Don't mirror the JSON structure. Instead, organize around the narrative: "What's happening → Why it matters → What's next."

**Document Structure**:

```markdown
# {topic} — Plain Language Briefing

> **One-line summary**: [Single sentence capturing the entire research in plain English]

> **Prepared for**: [Audience type] | **Date**: [Current date]

## The Big Picture
[2-3 paragraphs explaining the overall landscape. What are we looking at?
Why does this matter? Use an overarching analogy that frames the whole topic.]

## Key Findings

### 1. [Finding title — written as a plain-English insight]
**Why it matters**: [1-2 sentences]
[2-3 paragraphs of accessible explanation with concrete examples and numbers]

### 2. [Next finding]
...
[Repeat for each key finding, ordered by importance/impact]

## Connections & Patterns
[What threads connect the findings? What's the bigger story?
Use analogies to make cross-cutting themes visible.]

## What's Coming Next
[Future outlook in plain language. What should the reader watch for?
What decisions might they need to make?]

## Key Numbers at a Glance
| What | Number | Why It Matters |
|------|--------|----------------|
| [metric] | [value] | [plain-English significance] |
...

## Glossary
[Only if audience is "general audience" — define 10-15 key terms
that appeared in the briefing, in alphabetical order]
```

### Step 5: Review & Refine
After writing, re-read the document and check:
- [ ] Could a smart 16-year-old follow this?
- [ ] Does every section start with "why it matters"?
- [ ] Are there at least 3 concrete analogies?
- [ ] Are numbers translated into relatable comparisons?
- [ ] Is any paragraph longer than 5 sentences? (Split it)
- [ ] Does the document flow as a narrative, not a data dump?

Fix any issues found.

### Step 6: Output
- Save to `{topic}/explain.md`
- Display completion message with file path

## Output
```
{topic}/
├── explain.md          # Plain language briefing
```

## Follow-up Commands
- `/research-report` - Generate detailed technical report
- `/research-visualize` - Generate visual diagrams of findings
