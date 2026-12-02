# Visual Tools

Choose a tool after deciding what the reader needs to do.
Use the host’s visual tokens for typography, contrast, spacing, and semantic colors.
Match the figure to the content width in web and print.
Use labels the reader can read without tooltips or color alone.
Figures for the Squares profile use square frames.
Preserve behavior and meaning when adapting other examples to the project’s design
system.

| Reader task | Start with | Add a richer form when it helps |
| --- | --- | --- |
| Trace a transformation or compare a few states | Annotated stills or small multiples. Use reproducible vector or raster assets from one source. | Use an SVG diagram with browser controls or Canvas for a dense or continuously updated view. Squares’s movable square and mass readout show a question with a concrete control. |
| Check quantities, comparisons, or uncertainty | Matplotlib in the project’s locked Python environment. Export SVG or PDF where the edition supports it, plus a table or data download when exact values matter. | Add a browser plot when the reader must change inputs or explore more detail than a static view can carry. Bundle the selected module only on the relevant pages. |
| Follow relationships in a graph | Mermaid for a small flow or sequence. Use Graphviz `dot` for a directed layered graph, or `sfdp` for a large unlayered graph. Label edge types and give nodes stable IDs. | Use Cytoscape.js for a 2D network that needs selection, search, filtering, or focus on a neighborhood. Prefer a fixed or reproducible layout and pair it with a static graph or adjacency table. |
| Inspect spatial structure or densely connected neighborhoods | Compare a readable 2D view and focused subgraphs. | Test whether depth makes a particular relation easier to inspect. If it does, consider `3d-force-graph` with Three.js/WebGL. Add an anchored initial camera, a reset and focus action, node filtering, and a 2D projection or table. Explain what distance or depth means, if it encodes anything. |
| Compare totals inside a file or folder hierarchy | Use a sized tree or a sorted bar chart for exact comparison. Use `d3-hierarchy` for a squarified treemap when both nesting and part-to-whole size matter. | Borrow Metabrowser’s distinct bytes and file-count views, drill-down, consistent type colors, and bounded grouping of small cells into a remainder. Explain exclusions and reconcile subtotals to the companion table. |
| Follow a change over time | Use a timed storyboard or a small set of keyed frames. | Use an animation if timing, invariants, or coordinated motion are the teaching content. Choose an interactive when the reader needs to control the inputs. |

Use the project’s existing toolchain when it already supports the chosen approach.
For a small browser figure, start with native SVG or Canvas, ordinary HTML controls, and
a small per-figure JavaScript module.
Use type checking and an actual browser test when the interaction warrants them.
Keep data, layout configuration, render source, and exported assets reproducible.
Use a stable layout where repeated runs or changes between editions would otherwise
confuse comparisons.
Test screens, print, and offline or script-free fallbacks the reader will receive.
Compare the page’s bytes and requests with and without the optional feature.

[Squares interactive explainer](https://squaremath.org/papers/n11-lower-bounds-explainer.html)
·
[Matplotlib export backends](https://matplotlib.org/stable/users/explain/figure/backends.html)
· [Mermaid flowcharts](https://mermaid.js.org/syntax/flowchart.html) ·
[Graphviz layouts](https://graphviz.org/docs/layouts/) ·
[Cytoscape.js](https://js.cytoscape.org/) ·
[3D Force Graph](https://github.com/vasturiano/3d-force-graph) ·
[D3 treemap](https://d3js.org/d3-hierarchy/treemap) ·
[Metabrowser treemap layout](https://github.com/jlevy/metabrowser/blob/main/src/metabrowser/builtin_plugins/folder/treemap-layout.js)

## Plan a Mathematical Animation

Use a short scene plan before rendering.
For each scene, write the claim or question, the reference state, what visibly changes,
what stays fixed, and the frame or contrast the viewer should remember.
Give a viewer time to read equations.
Use consistent object identities and colors across states.
Keep an original visual design, narration, and examples.
3Blue1Brown’s linear transformations lesson is a useful example of anchoring motion to a
static reference grid.
[Linear transformations and matrices](https://www.3blue1brown.com/lessons/linear-transformations/)

Start new scripted scenes with Manim Community Edition in an isolated, locked Python
environment. Use release-specific installation instructions.
Its normal export uses PyAV. Install the needed TeX packages for equation rendering and
platform prerequisites for Cairo and Pango when the selected setup requires them.
Use FFmpeg separately for post-production tasks when needed.
Keep ManimGL available for a project that already uses its OpenGL renderer or authoring
workflow. Check the imports, scene API, and render requirements before adapting code
across engines.
[Manim Community installation](https://docs.manim.community/en/stable/installation.html)
· [ManimGL](https://github.com/3b1b/manim)

Adithya Kolavi’s MIT-licensed Manim Composer separates scene planning from rendering.
Its companion ManimCE and ManimGL skills cover the two engines’ distinct APIs.
Adapt the storyboard and preview practices above.
Before importing files into a project, review the source, use a pinned revision, retain
the required license notice, and validate examples against the selected release.
[Manim Composer](https://github.com/adithya-s-k/manim_skill/blob/cef045011722d285692e3381d12d4d637da56e18/skills/manim-composer/SKILL.md)
·
[ManimCE guide](https://github.com/adithya-s-k/manim_skill/blob/cef045011722d285692e3381d12d4d637da56e18/skills/manimce-best-practices/SKILL.md)
·
[ManimGL guide](https://github.com/adithya-s-k/manim_skill/blob/cef045011722d285692e3381d12d4d637da56e18/skills/manimgl-best-practices/SKILL.md)
·
[MIT license](https://github.com/adithya-s-k/manim_skill/blob/cef045011722d285692e3381d12d4d637da56e18/LICENSE)

Render a low-cost preview and inspect representative frames before the delivery render.
Check that motion matches the stated transformation and that labels stay visible.
Deliver scene source, a playable clip with a poster, captions when it has narration, and
a transcript or description.
Load video on demand.
Include a frame strip or static diagram that carries the same argument in Markdown and
PDF.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
