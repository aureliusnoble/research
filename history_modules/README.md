# UK History Modules Database — Russell Group + Oxbridge

## Status

**In progress — currently blocked by an account rate limit** that hit all 23 parallel scraping sub-agents before any of them could produce data. The limit resets at 7:50pm UTC; until then no further scraping is possible. The pipeline scaffolding is finished and ready to run as soon as raw TSVs exist.

## Scope (as agreed)

- **Universities (23):** all 24 Russell Group members minus Imperial (no history dept). Oxbridge included.
  - Birmingham, Bristol, Cambridge, Cardiff, Durham, Edinburgh, Exeter, Glasgow, KCL, Leeds, Liverpool, LSE, Manchester, Newcastle, Nottingham, Oxford, QMUL, Queen's Belfast, Sheffield, Southampton, UCL, Warwick, York.
- **Levels:** undergraduate + taught postgraduate (MA / MSt / MPhil / MSc taught modules). PhD listings excluded.
- **Departmental net:** History departments + clearly historical modules elsewhere — Classics (ancient history), Theology/Divinity (church/religious history), Modern Languages (area-studies historical modules), Politics (history of political thought), War Studies (KCL), Economic History (LSE), Slavonic/East European studies (UCL SSEES, Glasgow CEES, Birmingham CREES), Asian/Middle Eastern studies, History of Science/Medicine/Tech, History of Art.
- **Granularity:** every individual paper / module / option captured verbatim, including final-year specials and MA option modules where the most niche topics live.

## Files

- `raw_per_uni/{uni}.tsv` — one row per module, columns: `uni, department, level, year, code, title, summary, status`.
  - **Currently empty** — scraping not yet completed.
- `consolidate.py` — reads all TSVs, applies the four-tier classifier, emits CSVs + JSON.
- `classify.py` — heuristic four-tier classifier (keyword-based; tunable):
  - **Tier 1 (Region/Domain):** Britain & Ireland · Continental Europe · Americas · Africa · Asia · Middle East & North Africa · Global & Transnational · Methodology & Theory · Multi-region.
  - **Tier 2 (Period or sub-region):** Ancient · Medieval · Early Modern · Modern (1750-1914) · Contemporary (1914-) · Methodology · Unspecified.
  - **Tier 3 (Thematic lens):** Political & Diplomatic · Economic & Social · Cultural & Intellectual · Religious · Military & War · Imperial & Colonial · Gender & Sexuality · Race & Ethnicity · Science Technology & Medicine · Environmental · Legal & Constitutional · Migration & Mobility · Urban & Spatial · Public History & Heritage · Methodology & Theory · General/Multiple.
  - **Tier 4:** the verbatim module title (granular).

## Pipeline outputs (when populated)

- `modules_raw.csv` — every row, lightly normalised.
- `classified.csv` — every row + four tier tags.
- `frequency.csv` — granular topic → count of distinct unis offering it.
- `freq_tier1.csv` … `freq_tier4.csv` — frequencies aggregated at each tier.
- `dataset.json` — JSON dump of everything.

## Resume options

1. **Wait for rate-limit reset (7:50pm UTC) and re-launch all 23 agents in parallel.** Cleanest path. Same prompts, same target file paths.
2. **Slow direct scrape from the main session** using WebSearch (WebFetch is 403'd by most uni sites). Much slower, lossier, but doesn't depend on sub-agent quota.
3. **Hybrid:** wait + re-launch the harder ones (Oxford, Cambridge, UCL, LSE, Manchester, Edinburgh — each ~200+ modules) as agents; do the smaller ones (QMUL, Southampton, Cardiff) directly.
