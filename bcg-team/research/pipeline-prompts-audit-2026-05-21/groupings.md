# Группировки промтов (3 измерения)

Каждый из 51 промта помечен тремя ортогональными тегами:
- **Lens** — какая BCG-линза (D-A-F-O-C)
- **Phase** — фаза в pipeline (Research → Diagnosis → Synthesis → Selection → Presentation → Marketing)
- **Function** — тип артефакта на выходе

---

## Измерение 1 — по BCG-линзам (D / A / F / O / C)

### **D — Description (where to play)** — границы сегмента, конкуренты, экономика — 11 промт(ов)

| ID | Phase | Function | Score | Verdict |
|---|---|---|---|---|
| `05_market_map__segment_definition` | Diagnosis | strategic | 2.85 | **PASS** |
| `07_market_map__hypotheses` | Diagnosis | hypothesis | 2.85 | **PASS** |
| `18_customer_needs__hypotheses` | Diagnosis | hypothesis | 2.85 | **PASS** |
| `03_market_map__description` | Diagnosis | strategic | 2.80 | **PASS** |
| `08_description_lens__description_step` | Diagnosis | strategic | 2.80 | **PASS** |
| `25_bu_strategy__description` | Synthesis | strategic | 2.80 | **PASS** |
| `06_market_map__stress_test` | Diagnosis | stress-test | 2.50 | **PASS** |
| `16_customer_needs__strategic` | Diagnosis | strategic | 2.00 | **REVISE** |
| `02_market_map__strategic` | Diagnosis | strategic | 1.95 | **REVISE** |
| `17_customer_needs__target_audience` | Research | research | 1.60 | **FAIL** |
| `04_market_map__analyses` | Diagnosis | analysis | 1.45 | **FAIL** |

### **A — Advantage (how to win)** — moat, источники преимущества, RCA — 7 промт(ов)

| ID | Phase | Function | Score | Verdict |
|---|---|---|---|---|
| `13_moat__hypotheses` | Diagnosis | hypothesis | 2.85 | **PASS** |
| `10_moat__advantage` | Diagnosis | strategic | 2.80 | **PASS** |
| `26_bu_strategy__advantage` | Synthesis | strategic | 2.80 | **PASS** |
| `12_moat__questions` | Diagnosis | stress-test | 2.45 | **REVISE** |
| `09_moat__strategic` | Diagnosis | strategic | 1.95 | **REVISE** |
| `11_moat__analyses` | Diagnosis | analysis | 1.70 | **FAIL** |
| `40_marketing__direct_sales` | Marketing | MISFILED | 1.00 | **FAIL** |

### **F — Future** — эволюция, дисрапции, прогнозы — 7 промт(ов)

| ID | Phase | Function | Score | Verdict |
|---|---|---|---|---|
| `15_growth__hypotheses` | Diagnosis | hypothesis | 2.85 | **PASS** |
| `20_strategy_synthesis__future_step` | Synthesis | strategic | 2.85 | **PASS** |
| `21_strategy_synthesis__forecasts` | Synthesis | strategic | 2.85 | **PASS** |
| `27_bu_strategy__future_step` | Synthesis | strategic | 2.85 | **PASS** |
| `28_bu_strategy__forecasts` | Synthesis | strategic | 2.85 | **PASS** |
| `14_growth__strategic` | Diagnosis | strategic | 2.05 | **REVISE** |
| `37_final_report__7_new_growth_deep_dive` | Presentation | format-growth | 1.90 | **REVISE** |

### **O — Options** — варианты стратегии, портфельная развилка — 4 промт(ов)

| ID | Phase | Function | Score | Verdict |
|---|---|---|---|---|
| `22_strategy_synthesis__hypotheses` | Synthesis | hypothesis | 2.85 | **PASS** |
| `23_strategy_synthesis__strategies_list` | Synthesis | strategic | 2.80 | **PASS** |
| `19_strategy_synthesis__strategic` | Synthesis | strategic | 2.65 | **REVISE** |
| `33_final_report__3_portfolio_view` | Presentation | format-portfolio | 2.10 | **REVISE** |

### **C — Choice (selection)** — финальный выбор, обоснование, рекомендация — 5 промт(ов)

| ID | Phase | Function | Score | Verdict |
|---|---|---|---|---|
| `30_selection__selection` | Selection | selection | 3.00 | **PASS** |
| `50_portfolio_selection__portfolio_selection` | Selection | format-portfolio | 2.40 | **REVISE** |
| `42_strategy_selection__strategy_selection` | Selection | selection | 2.20 | **REVISE** |
| `35_final_report__5_comparative_analysis` | Presentation | format-compare | 1.90 | **REVISE** |
| `34_final_report__4_strategic_recommendations` | Presentation | format-gap | 1.60 | **FAIL** |

### **Не-линза** — research / utility / formatter / sales (не BCG-линза) — 17 промт(ов)

| ID | Phase | Function | Score | Verdict |
|---|---|---|---|---|
| `51_executive_summary_presentation__executive_summary` | Presentation | format-exec | 2.50 | **REVISE** |
| `41_marketing__organic` | Marketing | sales-organic | 2.40 | **REVISE** |
| `39_marketing__ads` | Marketing | sales-paid | 2.20 | **REVISE** |
| `48_presentation_segment__section_strategies_selection` | Presentation | format-deck | 2.20 | **REVISE** |
| `43_presentation_strategy__section_1_executive_needs` | Presentation | format-deck | 2.10 | **REVISE** |
| `46_presentation_segment__section_cover_landscape` | Presentation | format-deck | 2.10 | **REVISE** |
| `31_final_report__1_executive_summary` | Presentation | format-exec | 2.00 | **REVISE** |
| `36_final_report__6_core_business_deep_dive` | Presentation | format-ops | 2.00 | **REVISE** |
| `45_presentation_strategy__section_3_risks_value` | Presentation | format-deck | 2.00 | **REVISE** |
| `49_presentation_segment__section_risks_impact` | Presentation | format-deck | 2.00 | **REVISE** |
| `38_final_report__8_financial_roadmap` | Presentation | format-finance | 1.85 | **REVISE** |
| `44_presentation_strategy__section_2_business_growth` | Presentation | format-deck | 1.80 | **REVISE** |
| `47_presentation_segment__section_evolution_analyses` | Presentation | format-deck | 1.80 | **REVISE** |
| `29_segment_distillation__segment_distillation` | Utility | synthesis-utility | 1.75 | **FAIL** |
| `01_enrichment__enrichment` | Research | research | 1.45 | **FAIL** |
| `32_final_report__2_agenda` | Presentation | format-toc | 1.30 | **FAIL** |
| `24_strategy_synthesis__strategies_json` | Utility | extraction | 1.15 | **FAIL** |

**Наблюдение:** `Description` представлена 9 промтами (3 — дубликаты), `Advantage` — 6 (с одним misfiled), `Future` — 7 (3 дубликата 21/27/28), `Options` — 5, `Choice` — 5. Линза `Description` исследована избыточно (D-копии разбросаны по market_map / description_lens / bu_strategy / customer_needs); линза `Future` дублируется массово.

---

## Измерение 2 — по фазе pipeline

### **Research / Enrichment** — сбор исходных данных и обогащение брифа — 2 промт(ов)

| ID | Lens | Function | Score | Verdict |
|---|---|---|---|---|
| `17_customer_needs__target_audience` | Description | research | 1.60 | **FAIL** |
| `01_enrichment__enrichment` | NotLens | research | 1.45 | **FAIL** |

### **Diagnosis (BCG-линзы D, A, F)** — диагностика сегмента, конкурентов, рынка — 16 промт(ов)

| ID | Lens | Function | Score | Verdict |
|---|---|---|---|---|
| `05_market_map__segment_definition` | Description | strategic | 2.85 | **PASS** |
| `07_market_map__hypotheses` | Description | hypothesis | 2.85 | **PASS** |
| `13_moat__hypotheses` | Advantage | hypothesis | 2.85 | **PASS** |
| `15_growth__hypotheses` | Future | hypothesis | 2.85 | **PASS** |
| `18_customer_needs__hypotheses` | Description | hypothesis | 2.85 | **PASS** |
| `03_market_map__description` | Description | strategic | 2.80 | **PASS** |
| `08_description_lens__description_step` | Description | strategic | 2.80 | **PASS** |
| `10_moat__advantage` | Advantage | strategic | 2.80 | **PASS** |
| `06_market_map__stress_test` | Description | stress-test | 2.50 | **PASS** |
| `12_moat__questions` | Advantage | stress-test | 2.45 | **REVISE** |
| `14_growth__strategic` | Future | strategic | 2.05 | **REVISE** |
| `16_customer_needs__strategic` | Description | strategic | 2.00 | **REVISE** |
| `02_market_map__strategic` | Description | strategic | 1.95 | **REVISE** |
| `09_moat__strategic` | Advantage | strategic | 1.95 | **REVISE** |
| `11_moat__analyses` | Advantage | analysis | 1.70 | **FAIL** |
| `04_market_map__analyses` | Description | analysis | 1.45 | **FAIL** |

### **Synthesis** — стратегии, гипотезы, прогнозы по сегментам / BU — 9 промт(ов)

| ID | Lens | Function | Score | Verdict |
|---|---|---|---|---|
| `20_strategy_synthesis__future_step` | Future | strategic | 2.85 | **PASS** |
| `21_strategy_synthesis__forecasts` | Future | strategic | 2.85 | **PASS** |
| `22_strategy_synthesis__hypotheses` | Options | hypothesis | 2.85 | **PASS** |
| `27_bu_strategy__future_step` | Future | strategic | 2.85 | **PASS** |
| `28_bu_strategy__forecasts` | Future | strategic | 2.85 | **PASS** |
| `23_strategy_synthesis__strategies_list` | Options | strategic | 2.80 | **PASS** |
| `25_bu_strategy__description` | Description | strategic | 2.80 | **PASS** |
| `26_bu_strategy__advantage` | Advantage | strategic | 2.80 | **PASS** |
| `19_strategy_synthesis__strategic` | Options | strategic | 2.65 | **REVISE** |

### **Selection (Choice Lens)** — выбор стратегии (внутри сегмента + кросс-сегмент) — 3 промт(ов)

| ID | Lens | Function | Score | Verdict |
|---|---|---|---|---|
| `30_selection__selection` | Choice | selection | 3.00 | **PASS** |
| `50_portfolio_selection__portfolio_selection` | Choice | format-portfolio | 2.40 | **REVISE** |
| `42_strategy_selection__strategy_selection` | Choice | selection | 2.20 | **REVISE** |

### **Presentation** — слайды финального отчёта и сегментных презентаций — 16 промт(ов)

| ID | Lens | Function | Score | Verdict |
|---|---|---|---|---|
| `51_executive_summary_presentation__executive_summary` | NotLens | format-exec | 2.50 | **REVISE** |
| `48_presentation_segment__section_strategies_selection` | NotLens | format-deck | 2.20 | **REVISE** |
| `33_final_report__3_portfolio_view` | Options | format-portfolio | 2.10 | **REVISE** |
| `43_presentation_strategy__section_1_executive_needs` | NotLens | format-deck | 2.10 | **REVISE** |
| `46_presentation_segment__section_cover_landscape` | NotLens | format-deck | 2.10 | **REVISE** |
| `31_final_report__1_executive_summary` | NotLens | format-exec | 2.00 | **REVISE** |
| `36_final_report__6_core_business_deep_dive` | NotLens | format-ops | 2.00 | **REVISE** |
| `45_presentation_strategy__section_3_risks_value` | NotLens | format-deck | 2.00 | **REVISE** |
| `49_presentation_segment__section_risks_impact` | NotLens | format-deck | 2.00 | **REVISE** |
| `35_final_report__5_comparative_analysis` | Choice | format-compare | 1.90 | **REVISE** |
| `37_final_report__7_new_growth_deep_dive` | Future | format-growth | 1.90 | **REVISE** |
| `38_final_report__8_financial_roadmap` | NotLens | format-finance | 1.85 | **REVISE** |
| `44_presentation_strategy__section_2_business_growth` | NotLens | format-deck | 1.80 | **REVISE** |
| `47_presentation_segment__section_evolution_analyses` | NotLens | format-deck | 1.80 | **REVISE** |
| `34_final_report__4_strategic_recommendations` | Choice | format-gap | 1.60 | **FAIL** |
| `32_final_report__2_agenda` | NotLens | format-toc | 1.30 | **FAIL** |

### **Marketing / GTM** — ads / sales / organic — 3 промт(ов)

| ID | Lens | Function | Score | Verdict |
|---|---|---|---|---|
| `41_marketing__organic` | NotLens | sales-organic | 2.40 | **REVISE** |
| `39_marketing__ads` | NotLens | sales-paid | 2.20 | **REVISE** |
| `40_marketing__direct_sales` | Advantage | MISFILED | 1.00 | **FAIL** |

### **Utility** — extraction / distillation (не BCG-аналитика) — 2 промт(ов)

| ID | Lens | Function | Score | Verdict |
|---|---|---|---|---|
| `29_segment_distillation__segment_distillation` | NotLens | synthesis-utility | 1.75 | **FAIL** |
| `24_strategy_synthesis__strategies_json` | NotLens | extraction | 1.15 | **FAIL** |

**Наблюдение:** `Presentation` — самая большая фаза (13 промтов), и почти все REVISE из-за отсутствия counter-narrative + анти-сикофантности; это формат-слой, который в текущем виде делает декорированную, но не переоткрывающую презентацию. `Diagnosis` (17 промтов) — самая разнородная: содержит 4 'strategic', 2 'analyses', 2 'stress-test', 6 'hypotheses' (многие дубликаты), 2 'research'.

---

## Измерение 3 — по функции артефакта

### **strategic** — Tier-1 анализ сегмента/преимущества/будущего — 16 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `05_market_map__segment_definition` | Description | Diagnosis | 2.85 | **PASS** |
| `20_strategy_synthesis__future_step` | Future | Synthesis | 2.85 | **PASS** |
| `21_strategy_synthesis__forecasts` | Future | Synthesis | 2.85 | **PASS** |
| `27_bu_strategy__future_step` | Future | Synthesis | 2.85 | **PASS** |
| `28_bu_strategy__forecasts` | Future | Synthesis | 2.85 | **PASS** |
| `03_market_map__description` | Description | Diagnosis | 2.80 | **PASS** |
| `08_description_lens__description_step` | Description | Diagnosis | 2.80 | **PASS** |
| `10_moat__advantage` | Advantage | Diagnosis | 2.80 | **PASS** |
| `23_strategy_synthesis__strategies_list` | Options | Synthesis | 2.80 | **PASS** |
| `25_bu_strategy__description` | Description | Synthesis | 2.80 | **PASS** |
| `26_bu_strategy__advantage` | Advantage | Synthesis | 2.80 | **PASS** |
| `19_strategy_synthesis__strategic` | Options | Synthesis | 2.65 | **REVISE** |
| `14_growth__strategic` | Future | Diagnosis | 2.05 | **REVISE** |
| `16_customer_needs__strategic` | Description | Diagnosis | 2.00 | **REVISE** |
| `02_market_map__strategic` | Description | Diagnosis | 1.95 | **REVISE** |
| `09_moat__strategic` | Advantage | Diagnosis | 1.95 | **REVISE** |

### **analysis** — иммитация 'детального анализа' (15+ tools), JSON-out — 2 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `11_moat__analyses` | Advantage | Diagnosis | 1.70 | **FAIL** |
| `04_market_map__analyses` | Description | Diagnosis | 1.45 | **FAIL** |

### **stress-test** — контрарианский probe (Zap Test, провокации) — 2 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `06_market_map__stress_test` | Description | Diagnosis | 2.50 | **PASS** |
| `12_moat__questions` | Advantage | Diagnosis | 2.45 | **REVISE** |

### **hypothesis kit** — Strategy Validation Kit (3 hypotheses + interrogation + pre-mortem) — 5 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `07_market_map__hypotheses` | Description | Diagnosis | 2.85 | **PASS** |
| `13_moat__hypotheses` | Advantage | Diagnosis | 2.85 | **PASS** |
| `15_growth__hypotheses` | Future | Diagnosis | 2.85 | **PASS** |
| `18_customer_needs__hypotheses` | Description | Diagnosis | 2.85 | **PASS** |
| `22_strategy_synthesis__hypotheses` | Options | Synthesis | 2.85 | **PASS** |

### **selection** — выбор стратегии с Minto Pyramid — 2 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `30_selection__selection` | Choice | Selection | 3.00 | **PASS** |
| `42_strategy_selection__strategy_selection` | Choice | Selection | 2.20 | **REVISE** |

### **research** — сбор данных (CustDev / market enrichment) — 2 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `17_customer_needs__target_audience` | Description | Research | 1.60 | **FAIL** |
| `01_enrichment__enrichment` | NotLens | Research | 1.45 | **FAIL** |

### **extraction** — text → JSON — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `24_strategy_synthesis__strategies_json` | NotLens | Utility | 1.15 | **FAIL** |

### **distillation** — сжатие в краткое саммари — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `29_segment_distillation__segment_distillation` | NotLens | Utility | 1.75 | **FAIL** |

### **format / exec** — Executive Summary — 2 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `51_executive_summary_presentation__executive_summary` | NotLens | Presentation | 2.50 | **REVISE** |
| `31_final_report__1_executive_summary` | NotLens | Presentation | 2.00 | **REVISE** |

### **format / TOC** — оглавление — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `32_final_report__2_agenda` | NotLens | Presentation | 1.30 | **FAIL** |

### **format / portfolio** — BCG матрица слайд — 2 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `50_portfolio_selection__portfolio_selection` | Choice | Selection | 2.40 | **REVISE** |
| `33_final_report__3_portfolio_view` | Options | Presentation | 2.10 | **REVISE** |

### **format / gap** — Current vs Target — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `34_final_report__4_strategic_recommendations` | Choice | Presentation | 1.60 | **FAIL** |

### **format / compare** — сравнительная таблица — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `35_final_report__5_comparative_analysis` | Choice | Presentation | 1.90 | **REVISE** |

### **format / ops** — COO playbook слайды — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `36_final_report__6_core_business_deep_dive` | NotLens | Presentation | 2.00 | **REVISE** |

### **format / growth** — Growth playbook слайды — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `37_final_report__7_new_growth_deep_dive` | Future | Presentation | 1.90 | **REVISE** |

### **format / finance** — финансовая дорожная карта — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `38_final_report__8_financial_roadmap` | NotLens | Presentation | 1.85 | **REVISE** |

### **format / deck section** — секция презентации — 7 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `48_presentation_segment__section_strategies_selection` | NotLens | Presentation | 2.20 | **REVISE** |
| `43_presentation_strategy__section_1_executive_needs` | NotLens | Presentation | 2.10 | **REVISE** |
| `46_presentation_segment__section_cover_landscape` | NotLens | Presentation | 2.10 | **REVISE** |
| `45_presentation_strategy__section_3_risks_value` | NotLens | Presentation | 2.00 | **REVISE** |
| `49_presentation_segment__section_risks_impact` | NotLens | Presentation | 2.00 | **REVISE** |
| `44_presentation_strategy__section_2_business_growth` | NotLens | Presentation | 1.80 | **REVISE** |
| `47_presentation_segment__section_evolution_analyses` | NotLens | Presentation | 1.80 | **REVISE** |

### **sales — paid ads (Google Ads)** — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `39_marketing__ads` | NotLens | Marketing | 2.20 | **REVISE** |

### **sales — organic content (LinkedIn / Telegram)** — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `41_marketing__organic` | NotLens | Marketing | 2.40 | **REVISE** |

### **MISFILED — Advantage Lens в слоте direct_sales (баг)** — 1 промт(ов)

| ID | Lens | Phase | Score | Verdict |
|---|---|---|---|---|
| `40_marketing__direct_sales` | Advantage | Marketing | 1.00 | **FAIL** |

**Наблюдение:** `format-deck` (7 промтов) и `strategic` (13 промтов) — две крупнейшие функциональные группы. Внутри `strategic` 6 промтов — копии Description/Advantage/Future линз, распределённые по разным phase-buckets, что и создаёт массовое дублирование.

---

## Сводная кросс-таблица (Lens × Phase)

Количество промтов в каждой ячейке + средний weighted_score:

| Lens \ Phase | Research | Diagnosis | Synthesis | Selection | Presentation | Marketing | Utility | TOTAL |
|---|---|---|---|---|---|---|---|---|
| **Description** | 1 (avg 1.60) | 9 (avg 2.45) | 1 (avg 2.80) | – | – | – | – | **11** |
| **Advantage** | – | 5 (avg 2.35) | 1 (avg 2.80) | – | – | 1 (avg 1.00) | – | **7** |
| **Future** | – | 2 (avg 2.45) | 4 (avg 2.85) | – | 1 (avg 1.90) | – | – | **7** |
| **Options** | – | – | 3 (avg 2.77) | – | 1 (avg 2.10) | – | – | **4** |
| **Choice** | – | – | – | 3 (avg 2.53) | 2 (avg 1.75) | – | – | **5** |
| **NotLens** | 1 (avg 1.45) | – | – | – | 12 (avg 1.97) | 2 (avg 2.30) | 2 (avg 1.45) | **17** |

**Чтение таблицы:**
- `Description / Diagnosis` (8 промтов) — самая густая ячейка; здесь сидят 3 копии Description Lens.
- `Future / Synthesis` (4 промта) — здесь сидят 3 копии Future Lens (21, 27, 28 + 20).
- `NotLens / Presentation` (10 промтов) — формат-слой; среднего качества (~2.0-2.1).
- `Choice / Selection` (3 промта) — самая высокая средняя оценка из 'настоящих' линз.
