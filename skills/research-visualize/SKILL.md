---
user-invocable: true
description: Generate Excalidraw diagrams from deep research results — connection maps, strength matrices, flow diagrams, and cross-item relationship visualizations that render in any browser.
---

# Research Visualize - Excalidraw Diagram Generation

## Trigger
`/research-visualize`

## Purpose
Transform completed deep research results into visual arguments using Excalidraw diagrams. These diagrams should reveal patterns, relationships, and hierarchies that are invisible in text — making the research findings immediately graspable.

## Workflow

### Step 1: Locate Results & Load Data
Find `*/outline.yaml` in current working directory. Read:
- topic, items list from outline.yaml
- All completed JSON files from output_dir
- fields.yaml for field structure

Extract from each JSON:
- `connection_name` or item name
- `connection_type` / category
- `strength` (strong/moderate/emerging/latent)
- `directionality` (bidirectional/power-to-ag/ag-to-power)
- `revenue_potential` (if available)
- `client_segments` (if available)
- Key relationships between items (shared data sources, policy drivers, etc.)

### Step 2: Ask User — Diagram Type
Present diagram options based on research data:

**Option A: Connection Map (Recommended for most research)**
- Hub-and-spoke or network diagram
- Items as nodes, shared attributes as edges
- Color-coded by category, sized by strength
- Shows which items cluster together and which are isolated
- Best for: "How does everything connect?"

**Option B: Strength × Category Matrix**
- Grid layout: categories on one axis, strength levels on the other
- Items placed in their cell
- Visual density shows where the action is
- Best for: "Where are the strongest opportunities?"

**Option C: Flow Diagram — Value Chain**
- Left-to-right or top-to-bottom flow
- Shows how power market signals flow into agriculture (and vice versa)
- Traces causal chains (e.g., electricity price → fertilizer cost → crop cost)
- Best for: "How do these things cause each other?"

**Option D: Timeline / Maturity Landscape**
- Items arranged by strength (latent → emerging → moderate → strong)
- Shows the evolution trajectory of cross-team synergies
- Best for: "What's established vs. what's coming?"

**Option E: Custom** — User describes what they want to see

### Step 3: Design the Diagram

**Read the Excalidraw skill's design methodology first:**
Read `~/.claude/skills/excalidraw-diagram/SKILL.md` for the full design process, then read `~/.claude/skills/excalidraw-diagram/references/color-palette.md` for colors and `~/.claude/skills/excalidraw-diagram/references/element-templates.md` for JSON templates.

**Apply the Excalidraw skill's design process (Steps 0-4) to the research data:**

1. **Assess depth**: Research visualizations are comprehensive/technical — they need multi-zoom architecture (Level 1: overview, Level 2: category sections, Level 3: item details).

2. **Map items to visual patterns**:
   - Items with many connections → larger nodes, central placement
   - Isolated items → periphery
   - Strong connections → thick arrows (strokeWidth: 3)
   - Moderate connections → normal arrows (strokeWidth: 2)
   - Emerging/latent → dashed arrows (strokeStyle: "dashed", strokeWidth: 1)
   - Categories → colored container regions (use semantic colors from palette)
   - Bidirectional → double-headed arrows
   - One-directional → single arrows with direction label

3. **Category color mapping** (assign from palette):
   - Market Linkage → one color family
   - Methodological → another color family
   - Client-Facing → another color family
   - Data Sharing → another color family
   - External Drivers → another color family
   - Organizational → another color family
   - Resource Competition → another color family
   - Strategic → another color family

4. **Layout strategy by diagram type**:

   **Connection Map**:
   - Two anchor nodes: "Power Team" (left) and "Agriculture Team" (right)
   - Items arranged between them based on directionality
   - Bidirectional items centered, power-to-ag items left-of-center, ag-to-power right-of-center
   - Connecting lines between items that share data sources, methods, or clients
   - Category labels as section boundaries

   **Strength Matrix**:
   - 4 columns (Strong | Moderate | Emerging | Latent)
   - Rows by category
   - Items as labeled rectangles in their cell
   - Size reflects revenue potential or strategic value

   **Flow Diagram**:
   - Identify 3-5 key causal chains from the research
   - Map each chain as a horizontal flow
   - Show where chains intersect (shared nodes)
   - Include data examples at key transformation points

   **Maturity Landscape**:
   - Horizontal axis: maturity (left=latent, right=strong)
   - Vertical axis: categories (grouped)
   - Items as circles, sized by revenue potential
   - Connecting lines for related items

### Step 4: Generate Excalidraw JSON
Follow the Excalidraw skill's **section-by-section workflow** for large diagrams:

1. **Create base file** with JSON wrapper + first section (anchor nodes / title / legend)
2. **Add one category section per edit** — each category's items and their internal connections
3. **Add cross-category connections** — arrows between items in different sections
4. **Add legend and metadata** — color key, title, date, item count

Save to `{topic}/research-diagram.excalidraw`

**Naming conventions**:
- Element IDs: `{category_slug}_{item_slug}_{element_type}` (e.g., `market_linkage_bioenergy_rect`)
- Seed namespacing: category 1 uses 100xxx, category 2 uses 200xxx, etc.

### Step 5: Render & Validate (MANDATORY)
Follow the Excalidraw skill's render-view-fix loop:

```bash
cd ~/.claude/skills/excalidraw-diagram/references && uv run python render_excalidraw.py {topic}/research-diagram.excalidraw
```

1. Render to PNG
2. View the PNG using Read tool
3. Audit against design:
   - Does the visual structure reveal research patterns?
   - Are strong connections visually dominant?
   - Can you identify clusters and isolated items at a glance?
   - Is the category color coding consistent and readable?
4. Fix defects (overlaps, clipped text, misrouted arrows)
5. Re-render and repeat (2-4 iterations typical)

### Step 6: Generate Browser-Viewable HTML
After the diagram passes validation, create a standalone HTML file that embeds the Excalidraw JSON and renders interactively in any browser:

Save to `{topic}/research-diagram.html`:

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{topic} — Research Diagram</title>
  <style>
    body { margin: 0; padding: 0; overflow: hidden; }
    #excalidraw-container { width: 100vw; height: 100vh; }
  </style>
</head>
<body>
  <div id="excalidraw-container"></div>
  <script type="module">
    import { renderExcalidraw } from "https://esm.sh/@nicolo-ribaudo/excalidraw-static@0.1.2";
    const diagramData = DIAGRAM_JSON_HERE;
    const container = document.getElementById("excalidraw-container");
    renderExcalidraw(container, diagramData);
  </script>
</body>
</html>
```

**Important**: If the esm.sh import approach fails or is unavailable, fall back to a simpler approach:
- Generate a self-contained HTML that opens the `.excalidraw` file directly in excalidraw.com via URL parameter
- Or embed the PNG with pan/zoom controls using inline CSS/JS
- The goal is: user opens HTML in browser, sees the diagram. No server needed.

### Step 7: Output Summary
Display:
- Diagram type generated
- Number of items visualized
- Number of connections drawn
- File paths for .excalidraw, .png, and .html
- Instruction: "Open research-diagram.html in your browser for interactive viewing"

## Output
```
{topic}/
├── research-diagram.excalidraw    # Editable Excalidraw source
├── research-diagram.png           # Static rendered image
└── research-diagram.html          # Browser-viewable interactive version
```

## Design Principles (Research-Specific)

1. **Reveal, don't decorate.** The diagram should make patterns visible that aren't obvious from reading the report. If someone could get the same insight from a bullet list, the diagram failed.

2. **Strength is visual weight.** Strong connections = thick lines, large nodes, central placement. Emerging connections = thin dashed lines, smaller nodes, periphery. The eye should go to what matters most.

3. **Categories are neighborhoods.** Items in the same category should be visually grouped (proximity + color). Cross-category connections should cross these boundaries visibly — that's where the interesting insights live.

4. **Two anchor points.** For cross-team research, always establish the two teams (e.g., "Power Team" and "Agriculture Team") as fixed visual anchors. Everything else is positioned relative to these poles.

5. **Include a legend.** Research diagrams need a color/symbol key. Don't make viewers guess what the colors mean.

6. **Scale for the data.** 5 items → simple network. 15 items → grouped network. 27 items → matrix or categorized layout. Don't try to fit 27 nodes into a hub-and-spoke.

## Follow-up Commands
- `/research-explain` - Generate plain language briefing
- `/research-report` - Generate detailed technical report
