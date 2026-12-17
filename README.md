# DeepSeek-V4.1-Flash-1214 — Independent Frontier Benchmark Evaluation

[![Live Trilingual Report](https://img.shields.io/badge/Live_Interactive_Report-EN_%7C_%E7%AE%80%E4%B8%AD_%7C_%E7%B9%81%E4%B8%AD-1d4ed8?style=for-the-badge)](https://cliecy.github.io/deepseek-v4.1-flash-1214-frontier-eval/)
[![HLE-Diamond](https://img.shields.io/badge/HLE--Diamond-32.60%25_(1000%2F1000)-047857?style=flat-square)](./data/hle_diamond_breakdown.json)
[![BioMysteryBench](https://img.shields.io/badge/BioMysteryBench_v11-54.44%25_(90%2F90)-047857?style=flat-square)](./data/biomysterybench_breakdown.json)
[![ARC-AGI-3](https://img.shields.io/badge/ARC--AGI--3-3.20%25_RHAE_(25%2F25_Clean)-047857?style=flat-square)](./data/arc_agi_3_per_game.csv)
[![FrontierMath Erdos](https://img.shields.io/badge/FrontierMath_Erd%C5%91s-0.0%25_(68%2F68_Full)-047857?style=flat-square)](./data/frontiermath_erdos_per_problem.csv)

> **Interactive Trilingual Web Report (English / 简体中文 / 繁體中文・臺灣):**  
> 👉 **[https://cliecy.github.io/deepseek-v4.1-flash-1214-frontier-eval/](https://cliecy.github.io/deepseek-v4.1-flash-1214-frontier-eval/)**
>
> **Full Written Reports:** [English (`summary.md`)](./summary.md) · [简体中文 (`summary_zh-CN.md`)](./summary_zh-CN.md) · [繁體中文・臺灣 (`summary_zh-TW.md`)](./summary_zh-TW.md)  
> **Spreadsheet CSVs:** [English (`results.csv`)](./results.csv) · [简体中文 (`results_zh-CN.csv`)](./results_zh-CN.csv) · [繁體中文・臺灣 (`results_zh-TW.csv`)](./results_zh-TW.csv)

---

## Evaluation Coverage & Completion Status

All four publicly reproducible frontier benchmarks are **100% complete at full canonical scale** (`1,183` unique benchmark tasks; `690M+` total tokens):

| Benchmark | Final Status | Completed Scale | Notes |
| :--- | :--- | :--- | :--- |
| **HLE-Diamond** (`cais/hle-diamond`) | ✅ **Final (Full)** | `1,000 / 1,000` (Full) | Dual-judged (`Qwen4-35B` & `Gemma-4-31B`, `98.9%` agreement) |
| **BioMysteryBench v11** (`Anthropic/BioMysteryBench-full`) | ✅ **Final (Full)** | `90 / 90` (Full) + `5×5` Preview | Official Inspect harness, 90 local Docker containers, `0` cheating flags |
| **ARC-AGI-3** (Public 25 Games) | ✅ **Final (Full Clean)** | Pass 1 `25/25` ✅ · Pass 2 `15/15` ✅ (`0 api_error`) | Canonical clean `25/25` (`timeout=1800s`): **`3.20%` RHAE** (`24/183` levels, `18/25` L1+, `0/25` won) |
| **FrontierMath Erdős** (`LeanOpenProblems`) | ✅ **Final (Full `bloom_selection`)** | `68 / 68` (Full) | All 68 open problems (`30 min` active/problem, `literature=false`, `39.4` active hrs, Lean FRO `Comparator`) |
| **MysteryMechanism / CritPt v2 / FrontierCode 1.1** | ⛔ **Private / Unavailable** | — | Verified non-reproducible publicly (withheld environments/private scoring APIs) |

---

## Executive Conclusion / 核心结论

**EN:** **`DeepSeek-V4.1-Flash-1214` is NOT yet competitive with top closed frontier models (`Claude Fable 5.2`, `GPT-6.2/6.3 Astra`, `Gemini 4 Neon`) in broad difficult reasoning, parametric expert knowledge, visual-spatial world modeling, or original mathematical research — its standout gains are heavily concentrated in tool-grounded agent execution and text-only STEM reasoning.**

**中文：** **`DeepSeek-V4.1-Flash-1214` 尚未在广义高难度底层推理、专家参数知识、视觉交互世界模型或前沿数学原创证明上追平顶尖闭源模型；它最突出的能力跃升集中在「工具驱动的 Agent 科研/编码执行」与「纯文本 STEM 符号推理」两条轴上。**

- **Where it shines:**
  - **BioMysteryBench Full (90/90):** **`54.44%`** overall — **`63.01%` (`46/73`)** on human-solvable bioinformatics mysteries with **`100%` submit precision (`45/45` correct, `0` wrong submits, `0` cheating)**, plus **`17.65%` (`3/17`)** on human-unsolved mysteries (`hb010`, `hb021`, `hb045`).
  - **HLE-Diamond Text-Only Reasoning (`n=347`):** **`51.30%`** (Math **`49.19%`**, CS/AI **`42.11%`**, Physics **`40.98%`**) — a 2–3× leap over earlier `DeepSeek-V4-Pro` (`~13–16%`).
- **Where a 25–75 pp frontier gap persists:**
  - **Parametric Knowledge & Calibration:** HLE-Diamond Knowledge drops **2.29×** to **`19.80%`** (`n=500`), with **`47.94%`** overall RMS calibration error (`39.2%` of wrong answers claim $\ge 90\%$ confidence).
  - **Multimodal Vision & World Models:** Images cause a **`-19.27 pp`** drop on HLE-Diamond Reasoning (`51.30% → 32.03%`). On **ARC-AGI-3** (full `25/25` clean, `0` API errors), it clears Level 1+ on **`18/25`** games (`19/25` across both passes; `5/25` L2+, `vc33` L3/7 `18.18%`) — ~3.8× over prior `DeepSeek-V4.1-Flash` (`0.85%`) — yet wins **`0/25`** (**`3.20%` RHAE** vs `65–81%` closed frontier Standard harness) due to 32k-token visual overthinking spirals (`556` truncations).
  - **Research Mathematics:** **`0 / 68` (`0.0%`)** across the entire FrontierMath Erdős `bloom_selection` set (`39.4` active hours) — strong C/Python/SAT/SymPy/Lean sandbox execution (`2,448` tool calls; `15/68` edited `Spec.lean`, `10/68` called `submit_proof`), yet zero attempts eliminated `sorryAx` under Lean FRO `Comparator` verification.

---

## Summary Comparison Table

| Benchmark | Version | DeepSeek-V4.1-Flash-1214 | Best Frontier Model | Frontier Score | Gap | Scale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. MysteryMechanism** | Vals AI (222 sealed) | *Unavailable* | GPT-6.3 Astra (Max) | `60.81% ± 3.28%` | — | Private |
| **2. ARC-AGI-3** | Public 25 Games (`arc-agi 0.9.10`) | **`3.20%` RHAE** *(Clean `25/25`, `0 api_error`, `24/183` lvls; Pass 1 `2.61%`; best-of-2 `3.74%`)* | Claude Fable 5.2 (Standard) | `81.2%` *(GPT-6.2 `70.3%`)* | **`-78.0 pp`** | **Full Public `25/25`** |
| **3. HLE-Diamond** | `cais/hle-diamond` (1,000 Qs) | **`32.60% ± 2.91%`** *(Reas. `45.4%` [Text `51.3%` / Img `32.0%`], Know. `19.8%`)* | Claude Fable 5.2 (Max) | `~74.2%–80.2%` *(GPT-6.2/6.3 `~67–75%`)* | **`-41.6~-47.6 pp`** | **Full `1,000/1,000`** |
| **4. CritPt v2** | CritPt v2 (70 physics tasks) | *Unavailable (private API)* | Claude Fable 5.2 (Max) | `86.3%` *(GPT-6.3 `84.0%`)* | — | Private API |
| **5. FrontierMath Erdős** | `LeanOpenProblems` (`bloom_selection`, 68) | **`0.0%`** (`0/68`; `15/68` edited `Spec.lean`, `10/68` submitted, all `sorryAx`) | GPT-6.2 Astra | `10.3%` (`7/68`, `$300/72h`) | **`-10.3 pp`** | **Full `68/68`** |
| **6. FrontierCode 1.1 / 2.0** | Cognition v1.1 (100) / v2.0 (132) | *Unavailable* | Opus 5.5 / Fable 5.2 | `54.6%` / `50.2%` | — | Private |
| **7. BioMysteryBench v11** | Anthropic `task 2-B` (90 tasks) | **`54.44% ± 5.25%`** *(Solvable `63.01%` [`46/73`], Unsolved `17.65%` [`3/17`])* | Opus 5.5 / Mythos Prev. | `~89.3–90.1%` / `~30%` | **`-26.7 / -12.4 pp`** | **Full `90/90`** |

---

## Repository Structure

```text
.
├── index.html                           # Interactive trilingual dashboard (GitHub Pages entry)
├── summary.md                           # Full English technical report
├── summary_zh-CN.md                     # Full Simplified Chinese report (简体中文)
├── summary_zh-TW.md                     # Full Traditional Chinese report (繁體中文・臺灣)
├── results.csv                          # English master results CSV
├── results_zh-CN.csv                    # Simplified Chinese CSV (UTF-8 BOM)
├── results_zh-TW.csv                    # Traditional Chinese CSV (UTF-8 BOM)
├── configs.json                         # Exact serving & inference parameters
├── commit_shas.json                     # Exact canonical benchmark repo SHAs & HF dataset pins
├── data/
│   ├── arc_agi_3_per_game.csv           # Per-game public ARC-AGI-3 Pass 1 + Pass 2 scorecards
│   ├── frontiermath_erdos_per_problem.csv # Per-problem LeanOpenProblems execution & verification logs
│   ├── hle_diamond_breakdown.json       # Aggregated HLE-Diamond 1,000 metrics (no raw Q/A)
│   └── biomysterybench_breakdown.json   # Aggregated BioMysteryBench 90 + Preview 5x5 metrics
└── scripts/
    ├── run_hle_diamond.py               # Verbatim official HLE-Diamond runner & dual-judge evaluator
    ├── run_arc_agi_3.py                 # Zero-prior multimodal ARC-AGI-3 visual-grid runner
    └── build_bmb_full_images.py         # Local BioMysteryBench-full 90-container image builder
```

---

## Anti-Contamination & Data Policy

- All five cloned official benchmark repositories (`centerforaisafety/hle`, `safer-ai/biomysterybench-inspect`, `epoch-research/LeanOpenProblems`, `arcprize/ARC-AGI-3-Agents`, `arcprize/ARC-AGI`) were run **unmodified (`git status` clean)**; see [`commit_shas.json`](./commit_shas.json).
- To prevent benchmark contamination and comply strictly with Hugging Face gated dataset terms, **no raw questions, images, biological files, ground-truth answers, or answer-bearing transcripts** from `cais/hle-diamond` or `Anthropic/BioMysteryBench-full` are redistributed in this repository. Only aggregated statistics, public game/problem IDs, evaluation scripts, and reproducibility metadata are published.
