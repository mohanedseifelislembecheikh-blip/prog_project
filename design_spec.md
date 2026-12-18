# design_spec.md — T4Vr2-B1 Heart Failure deck & report

Design brief: "professional university style". Deck (16:9) + matched PDF report.

## 1. Visual concept

> **A scholarly editorial system on a warm paper ground:** deep academic-navy ink,
> a scholarly serif for display and numerals with a clean sans for body, numbered
> sections and hairline rules over a visible 12-column grid — with a single
> **burgundy accent reserved exclusively for the death event** (the positive class)
> and the one number that matters on each slide.

Why it fits the audience: a university examiner reads for rigour and honesty, not
spectacle. A paper-and-ink palette with a reserved accent reads as *evidence*, and
tying the only strong colour to the positive class means every red mark on the deck
is information, never decoration.

## 2. Palette (5 hues + tints)

| Hex | Name | Role | Paired text | Contrast |
|---|---|---|---|---|
| `#FAF8F3` | Paper | Background | Ink | 15.92:1 ✅ AA |
| `#FFFFFF` | White | Surface / cards | Ink | 16.90:1 ✅ AA |
| `#101E2B` | Ink | Primary text | Paper | 15.92:1 ✅ AA |
| `#8C1D2F` | Burgundy | **Accent — death event / key number only** | Paper | 8.48:1 ✅ AA |
| `#1F4E79` | Navy | Highlight — structure, rules, markers | Paper | 8.16:1 ✅ AA |

Tints (not new hues): `#5C6B78` muted text (5.17:1 on paper ✅), `#D8D3C8` hairline rule,
`#E7E2D8` panel fill. White on burgundy 9.01:1 ✅; white on navy 8.66:1 ✅.
All pairs verified numerically (`tmp/contrast.py`, WCAG 2.1).

## 3. Type scale (Georgia display / Segoe UI body)

| Token | Font | Size | Line height | Use |
|---|---|---|---|---|
| Display | Georgia Bold | 44 pt | 1.05 | Cover title |
| Giant numeral | Georgia Bold | 72 pt | 1.0 | Oversized-number slide |
| Stat numeral | Georgia Bold | 54 pt | 1.0 | Stat cards |
| H1 headline | Georgia Bold | 32 pt | 1.12 | Slide takeaway |
| H2 subhead | Segoe UI Semibold | 18 pt | 1.2 | Deck / slide subtitle |
| Body | Segoe UI | 12 pt | 1.35 | Paragraphs, table body |
| Caption | Segoe UI | 10 pt | 1.2 | Sources, figure notes |
| Footer | Segoe UI | 9 pt | 1.0 | Running footer, slide no. |

Headline 32 pt ÷ body 12 pt = **2.67×** (in the 2.5–3.5× band). Six sizes in use
(caption 10, body 12, subhead 18, headline 32, display 44, numerals 54/72).
Display face is Georgia — not Calibri/Arial/Helvetica/Times/Lato.

## 4. Grid

Slide 13.333 × 7.5 in (16:9). Margin **0.6 in** (≥ 0.6 required). Content width
12.133 in. **12 columns**, gutter 0.2 in, column 0.8278 in. Baseline unit 0.1 in;
vertical rhythm snapped to 0.1 in. Nothing placed within 0.4 in of any edge except
full-bleed background and the top/bottom rules.

## 5. Layout library (9 layouts)

```
1. INDEX COVER            2. SECTION DIVIDER         3. BIG STATEMENT
+-------------------+     +-------------------+      +-------------------+
| T4Vr2-B1  ·G2     |     |  01               |      |                   |
| DISPLAY TITLE     |     |  ─────────        |      |  H1 headline      |
| ─────             |     |  SECTION TITLE    |      |  one support line |
| subtitle          |     |  (oversized no.)  |      |                   |
| [mini class bar]  |     |                   |      |  footer           |
+-------------------+     +-------------------+      +-------------------+

4. OVERSIZED NUMBER       5. SPLIT NARRATIVE        6. DATA SPOTLIGHT
+-------------------+     +-------------------+      +-------------------+
|      0.101        |     | H1 headline       |      | H1 takeaway head  |
|      ─────        |     | ────┬──────────   |      | +---------------+ |
|  label + caption  |     | text│  chart/fig  |      | |  native chart | |
+-------------------+     +-----+-----------+      | +---------------+ |
                                                   | source line       |
                                                   +-------------------+
7. PROCESS TRACK          8. COMPARISON MATRIX      9. CLOSING ACTION
+-------------------+     +-------------------+      +-------------------+
| ①──②──③──④       |     | ▔▔▔▔▔▔▔▔▔▔ table  |      | H1 takeaway       |
| step  step step   |     | row  |  |  |  |   |      | ─────────────     |
| footer            |     | ✓hl  |  |  |  |   |      | can / cannot list |
+-------------------+     +-------------------+      | next steps        |
                                                     +-------------------+
```
Plus a **CALLOUT / PULL QUOTE** panel (bordered insight box) used inside layouts.

## 6. Narrative arc (13 slides)

| # | Layout | Single takeaway headline |
|---|---|---|
| 01 | Index Cover | Predicting death events from routine clinical records (n = 299). |
| 02 | Numbered Index / Roadmap | One assigned model, six sections, one honest question. |
| 03 | Data Spotlight (native class-count chart) | With 96 events against 203 survivors, recall beats accuracy. |
| 04 | Comparison Matrix | Cleaning stayed light and auditable — no imputation, outliers kept. |
| 05 | Process Track | Hyperparameters are chosen only inside each outer training fold. |
| 06 | Comparison Matrix (highlight) | The tuned, scaled model clears the baseline on every metric. |
| 07 | Data Spotlight (native metric chart) | Tuning lifts recall; the AUCs barely move. |
| 08 | Data Spotlight + matrix | The 80/20 and 50/50 hold-outs confirm the reference story. |
| 09 | Data Spotlight (confusion figure) | Errors fall on missed deaths, not on false alarms. |
| 10 | Oversized Number | Dropping two lab features costs about 0.10 recall. |
| 11 | Comparison Matrix | Against peer B5 the models trade recall for precision; four peers pending. |
| 12 | Callout + questions | Three claims we cannot make, and four questions for the instructor. |
| 13 | Closing Action | Shipped: an auditable pipeline at ROC-AUC ≈ 0.76. Next: finish the group comparison. |

## 7. Asset plan

| Asset | Slides | Production |
|---|---|---|
| Class-count column chart (Alive 203 / Death 96) | 03 | **Native pptx chart**, navy vs burgundy, direct labels, no gridlines |
| Metric column chart (ROC-AUC & PR-AUC by config) | 07 | **Native pptx chart**, ink/navy/burgundy series |
| Confusion-matrix figure | 09 | Embedded `figures/part2/reference_confusion_matrix.png` (matplotlib, 300 DPI) |
| Nested-tuning figure | 07 | Embedded `figures/part2/nested_tuning_average_precision.png` (300 DPI) |
| Reference results, tuning grid, hold-outs, group matrix | 06, 08, 11 | **Native pptx tables**, hairline borders, highlighted row |
| Section numerals, index markers, step nodes | all | Vector text + shapes (no clip art) |
| Rules, top/bottom bars, mini class bar | all | Vector rectangles |

Every decorative mark carries information: burgundy = death/positive class or the
key number; numerals = section order; navy rules = module boundaries.

## 8. Export plan

- **Fonts:** Georgia + Segoe UI are standard Windows fonts present on this machine.
  Both PDFs embed subsets only — no substitution fonts (verified; the report PDF
  carries exactly `Georgia-Bold`, `SegoeUI`, `SegoeUI-Bold`, `SegoeUI-Italic`).
- **Deck PDF from the final `.pptx`** via PowerPoint COM `SaveAs(..., 32)` → page
  size 13.333 × 7.5 in (960 × 540 pt), one slide per page, vector text/charts,
  13 pages.
- **Report PDF** authored **directly with `reportlab`** (vector, A4 portrait, 14
  pages) — *not* exported from Word. Word COM `Documents.Open` hangs on this
  machine, so the report is generated as a first-class PDF: warm-paper ground,
  navy/burgundy/ink palette, Georgia + Segoe UI embedded, auto-resolved table of
  contents, 28 real PDF outline bookmarks, and native "Page N of T" footers.
- **Metadata:** title, author, subject, keywords set on both PDFs.
- **Bookmarks:** the report PDF carries a sectioned outline (Executive summary,
  §1–§6, References); PowerPoint's PDF export adds no per-slide bookmarks
  (tooling limitation, noted in delivery).

### Environment adaptations (declared)
`/mnt/skills/*` SKILL.md files and LibreOffice/`pdffonts`/`pdftoppm` are **absent**.
The brief's rules are honoured; the *tooling* is substituted: `python-pptx` /
`python-docx` for authoring, Office COM for PDF/PNG export, and script-based
geometric QA instead of human visual diff.
