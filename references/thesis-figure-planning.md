# Thesis Figure Planning And Generation

Use this reference whenever a thesis chapter is being drafted, expanded, rebuilt, or prepared for Word/PDF delivery. The purpose is to make figures part of the argument and evidence plan, rather than an afterthought added during layout.

## 1. Start With A Figure Plan

Before substantial chapter drafting, inspect the outline, section purposes, available data, existing figures, formulas, and target length. Create one row for every visual candidate using `templates/thesis_figure_plan.md`.

A visual candidate is justified when a reader would understand an important relationship faster or more accurately from a figure than from prose alone. Typical candidates include:

- a process, mechanism, system boundary, or conceptual relationship;
- a technical route, experimental setup, model coupling, or variable hierarchy;
- a quantitative trend, comparison, uncertainty interval, distribution, map, or sensitivity result;
- a spatial arrangement, equipment geometry, sample image, or observed morphology;
- a literature taxonomy or evidence map with at least three meaningful branches.

Do not create decorative images. A humanities or theory chapter may legitimately end with zero new figures, but the figure plan must record why prose, a table, or an existing source figure is the more truthful form. For science, engineering, empirical, simulation, survey, or design chapters with multiple visualizable relationships, a zero-figure “complete chapter” normally indicates an unclosed figure-plan gate.

## 2. Choose The Generation Route From The Claim

| Figure class | Evidence source | Preferred route | Do not use |
|---|---|---|---|
| Data/result plot | User data, verified analysis output, model or simulation output | Python or the domain analysis stack; save the plotting code and deterministic data input | Generative image tools, invented values, manually drawn trends |
| Statistical uncertainty or comparison | Verified estimates and tests | Python/R/MATLAB with error bars, intervals, sample sizes, units, and a reproducible export | Decorative infographic tools that cannot preserve values |
| Map or spatial result | Verified coordinates, raster/vector layers, or public geodata | Python GIS or another reproducible geospatial pipeline | Image generation that fabricates geography |
| Formula-linked or geometry-sensitive schematic | Equations, dimensions, experimental setup, coupling logic | SVG, Mermaid, Word shapes, diagram code, CAD, or another editable vector route | Generative raster images with uncontrolled labels or geometry |
| Concept or mechanism illustration | A literature-grounded conceptual brief without quantitative geometry | Available image-generation plugin/tool such as `imagegen`, followed by scientific review and captioning as a schematic | Presenting the generated image as observed data, microscopy, field evidence, or an exact apparatus |
| Observed photo, micrograph, instrument output | User-supplied or verifiably licensed source image | Preserve the original or perform non-deceptive cleanup/cropping; retain provenance | Replacing missing observation with a generated image |
| Adapted literature figure | A source whose license/permission and scholarly need are known | Prefer a new evidence-faithful redraw with citation; otherwise follow permission and attribution rules | Copying a published figure merely because it is convenient |

If a concept figure contains labels, generate or add labels in an editable post-processing layer when possible. Image-generation tools are useful for the visual substrate, but exact terms, symbols, arrows, and Chinese typography require manual or programmatic verification.

## 3. Figure Brief

Each planned figure needs:

- figure ID and working title;
- section and insertion anchor, normally immediately after the paragraph that first interprets it;
- argumentative job: what claim or relationship the figure makes easier to inspect;
- evidence basis and epistemic status;
- figure class and chosen generation route;
- required data, equations, source images, or literature citations;
- axes, units, legend, color scale, panel labels, and accessibility needs;
- caption draft and thesis-facing source line;
- status: `planned / generated / inserted / verified / deferred`;
- defer reason and author input needed, if any.

Internal labels such as “supporting paper 1”, “three supplied papers”, “material bundle”, local filenames, or acquisition notes belong only in the evidence register. The figure caption and source line must use thesis-facing provenance such as an author-year citation, dataset name, experiment/simulation identifier, “本文计算”, or “本文绘制”.

## 4. Placement And Numbering

- Mention every figure in the main text before or at its placement; do not leave orphan figures.
- Place the figure after the paragraph that establishes why the reader needs it, not pages before its first mention.
- Use the school template's numbering and caption rules. Keep the figure number, title, source line, and note distinct when the template requires them.
- Do not make a caption carry the entire argument. The body text should identify the pattern or relationship, while the caption defines the object, scope, and necessary reading conditions.
- Do not promise a future figure number in clean thesis prose unless the figure exists or the task explicitly permits a visible placeholder.

## 5. Scientific And Visual QA

Before insertion:

- verify every plotted value against the input data or analysis output;
- verify axes, units, sample range, statistical status, legend, color scale, panel order, and any derived transformation;
- ensure generated concept art contains no invented equipment, impossible geometry, fake labels, pseudo-text, watermarks, or visually implied quantitative precision;
- distinguish `observed`, `calculated/simulated`, `adapted/redrawn`, and `schematic` in the caption or source line;
- export at the template's target physical size; use vector output for line art where possible and sufficient raster resolution for continuous-tone images;
- check grayscale and color-vision accessibility when color encodes meaning;
- render the final Word/PDF and inspect label size, cropping, whitespace, caption proximity, page breaks, and cross-references.

## 6. Completion Gate

A chapter-facing figure plan closes only when every row is one of:

- `verified`: generated or sourced, inserted, mentioned in the body, captioned, provenance-clean, and visually inspected in the final artifact;
- `deferred`: the exact missing data/source/permission/author decision is recorded, and the chapter is not described as fully complete if the deferred figure is required for a core claim;
- `not_applicable`: a brief discipline- and section-specific rationale explains why a figure would not improve or truthfully represent the argument.

Use `scripts/thesis_requirement_gate.py` for count-based checks and `scripts/thesis_docx_smoke_check.py` for the final Word package. Mechanical passes do not replace scientific review of the figure itself.
