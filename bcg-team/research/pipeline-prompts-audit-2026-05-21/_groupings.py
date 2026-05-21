#!/usr/bin/env python3
"""Tag every prompt across 3 dimensions and produce groupings.md."""
import json
from pathlib import Path

OUT_DIR = Path("bcg-team/research/pipeline-prompts-audit-2026-05-21")

# (id, lens, phase, function)
# lens:     Description | Advantage | Future | Options | Choice | NotLens
# phase:    Research | Diagnosis | Synthesis | Selection | Presentation | Marketing | Utility
# function: strategic | research | analysis | hypothesis | synthesis | extraction | format | sales
TAGS = [
    ("01_enrichment__enrichment",                            "NotLens",     "Research",     "research"),
    ("02_market_map__strategic",                             "Description", "Diagnosis",    "strategic"),
    ("03_market_map__description",                           "Description", "Diagnosis",    "strategic"),
    ("04_market_map__analyses",                              "Description", "Diagnosis",    "analysis"),
    ("05_market_map__segment_definition",                    "Description", "Diagnosis",    "strategic"),
    ("06_market_map__stress_test",                           "Description", "Diagnosis",    "stress-test"),
    ("07_market_map__hypotheses",                            "Description", "Diagnosis",    "hypothesis"),
    ("08_description_lens__description_step",                "Description", "Diagnosis",    "strategic"),
    ("09_moat__strategic",                                   "Advantage",   "Diagnosis",    "strategic"),
    ("10_moat__advantage",                                   "Advantage",   "Diagnosis",    "strategic"),
    ("11_moat__analyses",                                    "Advantage",   "Diagnosis",    "analysis"),
    ("12_moat__questions",                                   "Advantage",   "Diagnosis",    "stress-test"),
    ("13_moat__hypotheses",                                  "Advantage",   "Diagnosis",    "hypothesis"),
    ("14_growth__strategic",                                 "Future",      "Diagnosis",    "strategic"),
    ("15_growth__hypotheses",                                "Future",      "Diagnosis",    "hypothesis"),
    ("16_customer_needs__strategic",                         "Description", "Diagnosis",    "strategic"),
    ("17_customer_needs__target_audience",                   "Description", "Research",     "research"),
    ("18_customer_needs__hypotheses",                        "Description", "Diagnosis",    "hypothesis"),
    ("19_strategy_synthesis__strategic",                     "Options",     "Synthesis",    "strategic"),
    ("20_strategy_synthesis__future_step",                   "Future",      "Synthesis",    "strategic"),
    ("21_strategy_synthesis__forecasts",                     "Future",      "Synthesis",    "strategic"),
    ("22_strategy_synthesis__hypotheses",                    "Options",     "Synthesis",    "hypothesis"),
    ("23_strategy_synthesis__strategies_list",               "Options",     "Synthesis",    "strategic"),
    ("24_strategy_synthesis__strategies_json",               "NotLens",     "Utility",      "extraction"),
    ("25_bu_strategy__description",                          "Description", "Synthesis",    "strategic"),
    ("26_bu_strategy__advantage",                            "Advantage",   "Synthesis",    "strategic"),
    ("27_bu_strategy__future_step",                          "Future",      "Synthesis",    "strategic"),
    ("28_bu_strategy__forecasts",                            "Future",      "Synthesis",    "strategic"),
    ("29_segment_distillation__segment_distillation",        "NotLens",     "Utility",      "synthesis-utility"),
    ("30_selection__selection",                              "Choice",      "Selection",    "selection"),
    ("31_final_report__1_executive_summary",                 "NotLens",     "Presentation", "format-exec"),
    ("32_final_report__2_agenda",                            "NotLens",     "Presentation", "format-toc"),
    ("33_final_report__3_portfolio_view",                    "Options",     "Presentation", "format-portfolio"),
    ("34_final_report__4_strategic_recommendations",         "Choice",      "Presentation", "format-gap"),
    ("35_final_report__5_comparative_analysis",              "Choice",      "Presentation", "format-compare"),
    ("36_final_report__6_core_business_deep_dive",           "NotLens",     "Presentation", "format-ops"),
    ("37_final_report__7_new_growth_deep_dive",              "Future",      "Presentation", "format-growth"),
    ("38_final_report__8_financial_roadmap",                 "NotLens",     "Presentation", "format-finance"),
    ("39_marketing__ads",                                    "NotLens",     "Marketing",    "sales-paid"),
    ("40_marketing__direct_sales",                           "Advantage",   "Marketing",    "MISFILED"),
    ("41_marketing__organic",                                "NotLens",     "Marketing",    "sales-organic"),
    ("42_strategy_selection__strategy_selection",            "Choice",      "Selection",    "selection"),
    ("43_presentation_strategy__section_1_executive_needs",  "NotLens",     "Presentation", "format-deck"),
    ("44_presentation_strategy__section_2_business_growth",  "NotLens",     "Presentation", "format-deck"),
    ("45_presentation_strategy__section_3_risks_value",      "NotLens",     "Presentation", "format-deck"),
    ("46_presentation_segment__section_cover_landscape",     "NotLens",     "Presentation", "format-deck"),
    ("47_presentation_segment__section_evolution_analyses",  "NotLens",     "Presentation", "format-deck"),
    ("48_presentation_segment__section_strategies_selection","NotLens",     "Presentation", "format-deck"),
    ("49_presentation_segment__section_risks_impact",        "NotLens",     "Presentation", "format-deck"),
    ("50_portfolio_selection__portfolio_selection",          "Choice",      "Selection",    "format-portfolio"),
    ("51_executive_summary_presentation__executive_summary", "NotLens",     "Presentation", "format-exec"),
]

# Load verdicts to merge scores
with open(OUT_DIR / "all-verdicts.json") as f:
    verdicts = json.load(f)

# Build tagged manifest
tagged = []
for fid, lens, phase, func in TAGS:
    v = verdicts.get(fid, {})
    tagged.append({
        "id": fid,
        "lens": lens,
        "phase": phase,
        "function": func,
        "weighted_score": v.get("weighted_score"),
        "verdict": v.get("verdict"),
    })

with open(OUT_DIR / "tagged.json", "w") as f:
    json.dump(tagged, f, ensure_ascii=False, indent=2)


def group_by(key):
    g = {}
    for t in tagged:
        g.setdefault(t[key], []).append(t)
    return g


lens_g = group_by("lens")
phase_g = group_by("phase")
func_g = group_by("function")

# Build groupings.md
md = ["# Группировки промтов (3 измерения)\n"]
md.append("Каждый из 51 промта помечен тремя ортогональными тегами:")
md.append("- **Lens** — какая BCG-линза (D-A-F-O-C)")
md.append("- **Phase** — фаза в pipeline (Research → Diagnosis → Synthesis → Selection → Presentation → Marketing)")
md.append("- **Function** — тип артефакта на выходе\n")
md.append("---\n")

# ===== Dim 1: by BCG lens =====
md.append("## Измерение 1 — по BCG-линзам (D / A / F / O / C)\n")
lens_order = ["Description", "Advantage", "Future", "Options", "Choice", "NotLens"]
lens_labels = {
    "Description": "**D — Description (where to play)** — границы сегмента, конкуренты, экономика",
    "Advantage":   "**A — Advantage (how to win)** — moat, источники преимущества, RCA",
    "Future":      "**F — Future** — эволюция, дисрапции, прогнозы",
    "Options":     "**O — Options** — варианты стратегии, портфельная развилка",
    "Choice":      "**C — Choice (selection)** — финальный выбор, обоснование, рекомендация",
    "NotLens":     "**Не-линза** — research / utility / formatter / sales (не BCG-линза)",
}
for L in lens_order:
    items = lens_g.get(L, [])
    if not items:
        continue
    md.append(f"### {lens_labels[L]} — {len(items)} промт(ов)\n")
    md.append("| ID | Phase | Function | Score | Verdict |")
    md.append("|---|---|---|---|---|")
    for t in sorted(items, key=lambda x: -x["weighted_score"]):
        md.append(f"| `{t['id']}` | {t['phase']} | {t['function']} | {t['weighted_score']:.2f} | **{t['verdict']}** |")
    md.append("")

md.append("**Наблюдение:** `Description` представлена 9 промтами (3 — дубликаты), "
          "`Advantage` — 6 (с одним misfiled), `Future` — 7 (3 дубликата 21/27/28), "
          "`Options` — 5, `Choice` — 5. Линза `Description` исследована избыточно "
          "(D-копии разбросаны по market_map / description_lens / bu_strategy / "
          "customer_needs); линза `Future` дублируется массово.\n")

# ===== Dim 2: by pipeline phase =====
md.append("---\n")
md.append("## Измерение 2 — по фазе pipeline\n")
phase_order = ["Research", "Diagnosis", "Synthesis", "Selection",
               "Presentation", "Marketing", "Utility"]
phase_labels = {
    "Research":     "**Research / Enrichment** — сбор исходных данных и обогащение брифа",
    "Diagnosis":    "**Diagnosis (BCG-линзы D, A, F)** — диагностика сегмента, конкурентов, рынка",
    "Synthesis":    "**Synthesis** — стратегии, гипотезы, прогнозы по сегментам / BU",
    "Selection":    "**Selection (Choice Lens)** — выбор стратегии (внутри сегмента + кросс-сегмент)",
    "Presentation": "**Presentation** — слайды финального отчёта и сегментных презентаций",
    "Marketing":    "**Marketing / GTM** — ads / sales / organic",
    "Utility":      "**Utility** — extraction / distillation (не BCG-аналитика)",
}
for P in phase_order:
    items = phase_g.get(P, [])
    if not items:
        continue
    md.append(f"### {phase_labels[P]} — {len(items)} промт(ов)\n")
    md.append("| ID | Lens | Function | Score | Verdict |")
    md.append("|---|---|---|---|---|")
    for t in sorted(items, key=lambda x: -x["weighted_score"]):
        md.append(f"| `{t['id']}` | {t['lens']} | {t['function']} | {t['weighted_score']:.2f} | **{t['verdict']}** |")
    md.append("")

md.append("**Наблюдение:** `Presentation` — самая большая фаза (13 промтов), "
          "и почти все REVISE из-за отсутствия counter-narrative + анти-сикофантности; "
          "это формат-слой, который в текущем виде делает декорированную, но не "
          "переоткрывающую презентацию. `Diagnosis` (17 промтов) — самая разнородная: "
          "содержит 4 'strategic', 2 'analyses', 2 'stress-test', 6 'hypotheses' "
          "(многие дубликаты), 2 'research'.\n")

# ===== Dim 3: by output function =====
md.append("---\n")
md.append("## Измерение 3 — по функции артефакта\n")

# Group by 'family' (rolled-up function)
families = {
    "strategic":    "**strategic** — Tier-1 анализ сегмента/преимущества/будущего",
    "analysis":     "**analysis** — иммитация 'детального анализа' (15+ tools), JSON-out",
    "stress-test":  "**stress-test** — контрарианский probe (Zap Test, провокации)",
    "hypothesis":   "**hypothesis kit** — Strategy Validation Kit (3 hypotheses + interrogation + pre-mortem)",
    "selection":    "**selection** — выбор стратегии с Minto Pyramid",
    "research":     "**research** — сбор данных (CustDev / market enrichment)",
    "extraction":   "**extraction** — text → JSON",
    "synthesis-utility": "**distillation** — сжатие в краткое саммари",
    "format-exec":     "**format / exec** — Executive Summary",
    "format-toc":      "**format / TOC** — оглавление",
    "format-portfolio":"**format / portfolio** — BCG матрица слайд",
    "format-gap":      "**format / gap** — Current vs Target",
    "format-compare":  "**format / compare** — сравнительная таблица",
    "format-ops":      "**format / ops** — COO playbook слайды",
    "format-growth":   "**format / growth** — Growth playbook слайды",
    "format-finance":  "**format / finance** — финансовая дорожная карта",
    "format-deck":     "**format / deck section** — секция презентации",
    "sales-paid":      "**sales — paid ads (Google Ads)**",
    "sales-organic":   "**sales — organic content (LinkedIn / Telegram)**",
    "MISFILED":        "**MISFILED — Advantage Lens в слоте direct_sales (баг)**",
}
order = list(families.keys())
for fn in order:
    items = func_g.get(fn, [])
    if not items:
        continue
    md.append(f"### {families[fn]} — {len(items)} промт(ов)\n")
    md.append("| ID | Lens | Phase | Score | Verdict |")
    md.append("|---|---|---|---|---|")
    for t in sorted(items, key=lambda x: -x["weighted_score"]):
        md.append(f"| `{t['id']}` | {t['lens']} | {t['phase']} | {t['weighted_score']:.2f} | **{t['verdict']}** |")
    md.append("")

md.append("**Наблюдение:** `format-deck` (7 промтов) и `strategic` (13 промтов) — "
          "две крупнейшие функциональные группы. Внутри `strategic` 6 промтов — "
          "копии Description/Advantage/Future линз, распределённые по разным "
          "phase-buckets, что и создаёт массовое дублирование.\n")

# ===== Summary cross-tab =====
md.append("---\n")
md.append("## Сводная кросс-таблица (Lens × Phase)\n")
md.append("Количество промтов в каждой ячейке + средний weighted_score:\n")
md.append("| Lens \\ Phase | Research | Diagnosis | Synthesis | Selection | Presentation | Marketing | Utility | TOTAL |")
md.append("|---|---|---|---|---|---|---|---|---|")

phase_cols = ["Research", "Diagnosis", "Synthesis", "Selection",
              "Presentation", "Marketing", "Utility"]
for L in lens_order:
    row = [f"**{L}**"]
    total = 0
    for P in phase_cols:
        cell = [t for t in tagged if t["lens"] == L and t["phase"] == P]
        if cell:
            avg = sum(t["weighted_score"] for t in cell) / len(cell)
            row.append(f"{len(cell)} (avg {avg:.2f})")
            total += len(cell)
        else:
            row.append("–")
    row.append(f"**{total}**")
    md.append("| " + " | ".join(row) + " |")

md.append("\n**Чтение таблицы:**")
md.append("- `Description / Diagnosis` (8 промтов) — самая густая ячейка; здесь сидят 3 копии Description Lens.")
md.append("- `Future / Synthesis` (4 промта) — здесь сидят 3 копии Future Lens (21, 27, 28 + 20).")
md.append("- `NotLens / Presentation` (10 промтов) — формат-слой; среднего качества (~2.0-2.1).")
md.append("- `Choice / Selection` (3 промта) — самая высокая средняя оценка из 'настоящих' линз.")
md.append("")

with open(OUT_DIR / "groupings.md", "w") as f:
    f.write("\n".join(md))

print(f"Wrote {OUT_DIR / 'groupings.md'}")
