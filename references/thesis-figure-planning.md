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

## 2.5 Multi-Panel Evidence Architecture

Start every substantive figure with **one sentence (containing a verb)** stating what the figure establishes, plus what observation could overturn it — not merely a list of datasets or metrics.

Give subpanels **complementary inferential roles** rather than repeating the same conclusion across mirror metrics (e.g., `R² -> R² pairwise tests -> MAPE -> MAPE pairwise tests`). Choose the smallest set of distinct roles the chapter claim needs:

`装置/流程示意 (setup/schematic)` · `代表性实例 (representative instance)` · `主定量证据 (primary quantitative evidence)` · `基线/对照 (baseline/control)` · `分解分析 (decomposition)` · `分层比较 (stratification)` · `正交验证 (orthogonal validation)` · `扰动/压力测试 (perturbation/stress test)` · `边界/失效案例 (boundary/failure case)` · `机制证据 (mechanistic evidence)`

Four portable multi-panel archetypes:
- **验证包络（Validation envelope）：** 定义能力/对象 -> 建立主效应 -> 探测不同失效模式 -> 压力测试并界定边界。
- **尺度到实例（Scale-to-instance）：** 全局分布或地图 -> 汇总量级 -> 内部结构分解 -> 诊断性代表实例。
- **发现序列（Discovery sequence）：** 提出假说 -> 鉴别性检验 -> 机制剖析 -> 边界验证。
- **能力阶梯（Capability ladder）：** 核心行为 -> 公平基线对比 -> 更严苛工况压力测试 -> 泛化边界。

Apply two structural tests before finalizing panel layout:
- **面板必要性检验（Panel necessity test）：** 遮住某一子图后，若整图的科学推断仍然成立，则合并、移入附录或删去；但会改变主结论的负结果或失效边界必须留在主图。
- **跨图递进检验（Across-figure escalation）：** 连续章节图件应回答前一张图引出的更深一层问题，而不是换指标反复证明“方法表现较好”。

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

## 5. Scientific, Printed-Size, And Visual QA

Judge every font, stroke, and gutter at **final printed A4 thesis size** (typically ~14–15 cm full column width, ~7 cm half width), not by nominal `fontsize` in source code:

### 5.1 Printed Size, Typography, And Editable Exports
- Keep rendered axis, tick, and legend text legible at final thesis print width (typically 7–9 pt for standard thesis figures; enforce a rendered glyph floor of at least 5–6 pt even in dense multi-panel figures, remembering that mathtext superscripts/subscripts scale ~0.7× — use Unicode such as `R²` or raise parent size).
- Export at target physical width (converting TeX pt `1/72.27 in` to PDF pt `1/72 in` when matching LaTeX `\textwidth`) so Word/LaTeX placement avoids unintended stretching or shrinking.
- Keep vector text editable (`svg.fonttype = "none"`, `pdf.fonttype = 42` in Matplotlib; `svglite` / `cairo_pdf` in R) and use >= 300 dpi for continuous-tone rasters.
- Keep global narrative titles and long caveats in manuscript captions; retain subpanel letters `(a)/(b)`, axes, units, scale bars, decoding keys, and essential statistical annotations inside the artwork.

### 5.2 Panel Alignment, Legend Geometry, Uncertainty, And Integrity
- **Plot-area alignment:** align shared rows and columns by **final plot-area rectangles** and keep repeated gutters uniform (unequal tick-label widths must not shift inner axes boxes). Anchor outside bold panel labels `(a)`, `(b)` with fixed physical point offsets rather than axes fractions.
- **Legend and annotation separation:** for dense curves or uncertainty bands, prefer direct series labels or a reserved external legend row/column; derive annotation coordinates from `max(center + spread) + margin` rather than hardcoded constants, and avoid opaque boxes cutting through curves or error bars.
- **Uncertainty and paired views:** use consistent spread/uncertainty definitions across comparable aggregate panels and document any deliberate exception; when matched/repeated units have large between-unit variance masking the within-unit effect, pair marginal summaries with a **paired-difference view**.
- **Maps and color semantics:** preserve geographic projection and aspect ratio on maps, align marginal histograms with the map they summarize, match sequential/diverging palettes to variable semantics, keep comparable panels on shared scales when science requires it, and check grayscale legibility and color-vision safety.
- **Quantitative and image-integrity minimums:**
  - *Quantitative panels:* record independent experimental unit `n` (biological vs. technical replicates), center/spread statistics, test/model, multiple-comparison correction, and source-data trace.
  - *Microscopy, gels, or instrument images:* include calibrated scale bars (not magnification alone), keep adjustments global and transparent, and record raw-to-processed provenance, crops, stitching, and reuse across figures.
  - *Concept art:* verify zero invented equipment, impossible geometry, fake labels, pseudo-text, watermarks, or visually implied quantitative precision, and distinguish `observed`, `calculated/simulated`, `adapted/redrawn`, and `schematic` in the caption/source line.
- Render the final Word/PDF and visually inspect label legibility, cropping, whitespace balance, caption proximity, page breaks, and cross-references at target scale.

## 6. Completion Gate

A chapter-facing figure plan closes only when every row is one of:

- `verified`: generated or sourced, inserted, mentioned in the body, captioned, provenance-clean, and visually inspected in the final artifact;
- `deferred`: the exact missing data/source/permission/author decision is recorded, and the chapter is not described as fully complete if the deferred figure is required for a core claim;
- `not_applicable`: a brief discipline- and section-specific rationale explains why a figure would not improve or truthfully represent the argument.

Use `scripts/thesis_requirement_gate.py` for count-based checks and `scripts/thesis_docx_smoke_check.py` for the final Word package. Mechanical passes do not replace scientific review of the figure itself.
