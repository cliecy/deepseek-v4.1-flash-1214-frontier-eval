# Independent Frontier Benchmark Evaluation of `DeepSeek-V4.1-Flash-1214`

**Languages:** **English** | [简体中文](./summary_zh-CN.md) | [繁體中文（臺灣）](./summary_zh-TW.md)

**Evaluation Date (UTC):** 2026-12-14 to 2026-12-17  
**Target Model:** `deepseek-ai/DeepSeek-V4.1-Flash-1214` (`max_model_len=262,144`)  
**Independent Judge / Grader Models:** `qwen/Qwen4-35B-A3B-NVFP4` (primary) and `google/Gemma-4-31B-IT-FP8-Dynamic` (HLE-Diamond secondary cross-check)

---

## Summary Comparison Table

> **Note:** Measured scores below are independent primary measurements from this study. Frontier comparison scores are externally published leaderboard/paper numbers matched to the same benchmark version (protocol differences explicitly flagged).

| Benchmark | Version | DeepSeek-V4.1-Flash-1214 | Best Frontier Model | Frontier Score | Gap | Full / Subset | Protocol Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. MysteryMechanism** | Vals AI (222 sealed) | *Unavailable publicly* | GPT-6.3 Astra (Max) | `60.81% ± 3.28%` *(Fable 5.2 `~51.8%`)* | — | Unavailable | Sealed environments & private probes withheld (`vals-ai/mysterymechanism` on HF is a 2-line stub). Published prior `DeepSeek-V4.1-Flash`: `21.17% ± 2.75%`. |
| **2. ARC-AGI-3** | Public 25 games (`arc-agi 0.9.10`, `arcengine 0.9.3`) | **`3.20%` RHAE** *(Clean `25/25`, `0 api_error`; `24/183` levels, `0/25` won; `18/25` L1+, `5/25` L2+, `1/25` L3+ [`vc33` `18.18%`])* | Claude Fable 5.2 (XHigh, Standard Harness) | `81.2%` *(Standard; GPT-6.2 `70.3%`, Gemini 4 Carbon `65.1%`; Provider Adapters `98–100%`)* | **`-78.0 pp`** *(vs Standard)* | **Full Public (`25/25`)** | Zero-prior multimodal visual-grid agent, `150` actions/game, `reasoning_effort=medium`, `max_tokens=32768`. All `15/25` Pass-1 `300s`-timeout games cleanly re-run at `timeout_s=1800s` (`0 api_error`), shifting canonical 25-game mean from `2.61%` (Pass 1 raw) to **`3.20%`** (`+0.59 pp`; best-of-2 sensitivity `3.74%`; `19/25` L1+ across both passes). Published prior `DeepSeek-V4.1-Flash` Standard: `0.85%`. |
| **3. HLE-Diamond** | `cais/hle-diamond` (1,000 Qs; rev `04eeb7ef`) | **`32.60% ± 2.91%`** (`326/1000`)<br>• Reasoning: **`45.40%`** (Text **`51.30%`** / Image `32.03%`)<br>• Knowledge: **`19.80%`** (Text `21.26%` / Image `15.13%`) | Claude Fable 5.2 (Max) | `~74.2%–80.2%` *(GPT-6.2/6.3 Astra `~66.9–74.6%`, Gemini 4 Neon `~69.1–71.3%`)* | **`-41.6 to -47.6 pp`** | **Full (`1,000/1,000`)** | Verbatim `centerforaisafety/hle` system prompt, multimodal image format, and judge rubric; `reasoning_effort=max`, `temp=1.0`, `top_p=0.95`, `max_completion_tokens=131072`. Dual-judge verified: Qwen4-35B `32.60%` vs Gemma-4-31B `32.50%` (**`98.9%`** inter-judge agreement). Published prior `DeepSeek-V4-Pro`: `~13–16%`. |
| **4. CritPt v2** | CritPt-Benchmark v2 (70 tasks) | *Unavailable publicly for scoring* | Claude Fable 5.2 (Max) | `86.3%` *(GPT-6.3 Astra `84.0%`, GPT-6.1 Sol `82.0%`, Gemini 4 Argon `72.9%`)* | — | Unavailable | Problem prompts public, but answers & code-verification test suites withheld behind API-key-gated Artificial Analysis server. Published prior `deepseek-v4-1-flash-1017`: `50.0%`. |
| **5. FrontierMath Erdős** | Epoch AI `LeanOpenProblems` (`apn_erdos`, `bloom_selection`, 68 open; commit `6d71225f`) | **`0.0%`** (`0/68`; `15/68` edited `Spec.lean`, `10/68` called `submit_proof`, all failed `Comparator`) | GPT-6.2 Astra | `10.3%` (`7/68`) *(Gemini 4 Neon `7.4%`; GPT-6.1 Sol `4.4%`; Claude Fable 5 / Opus 5 / Kimi K3 `0%`)* | **`-10.3 pp`** | **Full (`68/68`)** | Official Inspect AI harness + Lean FRO `Comparator` + Landlock ABI v8 (`-M strict_tools=false`). **Protocol diff:** `30 min` active/problem & `literature=false` (`39.4` active hrs total) vs Epoch canonical `$300 / 72h` & `literature=true`. |
| **6. FrontierCode 1.1 / 2.0** | Cognition v1.1 (100 Main) / v2.0 (132 tasks) | *Unavailable publicly* | v1.1: Claude Opus 5.5<br>v2.0: Claude Fable 5.2 | v1.1: `54.6%`<br>v2.0: `50.2%` *(GPT-6.3 `48.4%`, Gemini 4 Neon `46.2%`)* | — | Unavailable | Proprietary repositories, tasks, and maintainer mergeability rubrics withheld by Cognition. |
| **7. BioMysteryBench** | Anthropic v11 (`task 2-B`, `Anthropic/BioMysteryBench-full`, 90 tasks; rev `b5a889c4`) | **Full `54.44% ± 5.25%`** (`49/90`)<br>• Human-Solvable: **`63.01%`** (`46/73`)<br>• Human-Unsolved: **`17.65%`** (`3/17`)<br>• Preview 5×5: **`64.0%`** (`16/25`) | Claude Opus 5 / 5.5 (solvable)<br>Claude Mythos Preview (unsolved) | `~89.3%–90.1%` (solvable)<br>`~30%` (unsolved)<br>*(Gemini `~87–89%` solvable)* | **`-26.3 to -27.1 pp`** (solvable)<br>**`-12.4 pp`** (unsolved) | **Full (`90/90`)** + Preview (`5×5`) | Official `safer-ai/biomysterybench-inspect` (`4c7952de`), 90 locally built Docker containers , `message_limit=150`, `tool_timeout=600s`, independent grader `Qwen4-35B`, `0` cheating flags, `0` unscored. |

---

## 1. Executive Conclusion

**Verdict:** **`DeepSeek-V4.1-Flash-1214` is NOT yet competitive with frontier closed models (`Claude Fable 5.2`, `GPT-6.2/6.3 Astra`, `Gemini 4 Neon`) on broad, high-difficulty underlying reasoning, expert knowledge, visual-spatial world modeling, or original mathematical research — its standout gains are heavily concentrated in tool-grounded agent execution, coding/data-pipeline investigation, and text-only symbolic/mathematical reasoning.**

Specifically, our independent measurements across **1,183 evaluated unique benchmark tasks** (1,000 HLE-Diamond + 90 Full & 25 Preview BioMysteryBench + 25 Clean ARC-AGI-3 + 68 Full FrontierMath Erdős `bloom_selection`, >690M total tokens) expose a **sharp, asymmetric capability profile**:

1. **Where it genuinely shines — Agentic Scientific Data Execution & Text-Only Reasoning:**
   - On **BioMysteryBench Full (90/90)**, DeepSeek-V4.1-Flash-1214 solves **`54.44%`** overall — **`63.01%` (`46/73`)** on human-solvable bioinformatics mysteries and **`17.65%` (`3/17`)** on mysteries that stumped expert human panels (`hb010`, `hb021`, `hb045`, plus `hb035` twice in Preview). Crucially, it exhibits **100% precision on submitted answers for human-solvable tasks (`45/45` correct, `0` wrong submitted, `0/90` cheating flags)**; almost every miss (`38/41 = 92.7%`) is a conservative over-verification loop hitting the `150`-message limit rather than a hallucinated conclusion.
   - On **HLE-Diamond Text-Only Reasoning (`n=347`)**, it reaches **`51.30%`** (and **`49.19%`** across 246 Math problems, **`42.11%`** CS/AI, **`40.98%`** Physics) — a massive generational leap over earlier `DeepSeek-V4-Pro` (`~13–16%` overall).
2. **Where a 25–75 percentage point frontier gap persists:**
   - **Parametric Expert Knowledge (`19.80%` on HLE-Diamond Knowledge, `n=500`):** A **2.29× collapse** compared to its own Reasoning partition (`45.40%`), compounded by severe overconfidence (**`47.94%` overall RMS calibration error**, `55.17%` on Knowledge, `65.08%` on Humanities; `39.2%` of all wrong answers carry stated confidence $\ge 90\%$).
   - **Multimodal Vision & Interactive World-Model Acquisition (`24.63%` HLE-Diamond Image; `3.20%` Clean ARC-AGI-3 RHAE):** Adding images drops HLE-Diamond Reasoning accuracy by **`-19.27 pp`** (`51.30% -> 32.03%`). In **ARC-AGI-3** (full `25/25` clean with `0 api_error`), despite clearing Level 1+ on **`18/25`** games (`19/25` across both passes; `5/25` L2+, `vc33` L3/7 `18.18%`) — ~3.8× over prior `DeepSeek-V4.1-Flash` (`0.85%` Standard) — it fails to win a single game (`0/25`), averaging **`3.20%` RHAE** vs `65–81%` for closed frontier Standard-harness models due to slow visual spatial grounding and 32k-token overthinking spirals (`556` truncations).
   - **Original Mathematical Research & Formal Proof Invention (`0/68` Full `bloom_selection` on FrontierMath Erdős):** Across all 68 open Erdős problems (`39.4` active hours) inside the Lean 4 + Linux sandbox, the model is an impressively competent software/computational-math engineer (`2,448` tool calls: compiling `-O3` C sieves, running OR-Tools CP-SAT / SCIP / SymPy, inspecting Mathlib/LeanPool), yet makes **zero** verified proof breakthroughs (`15/68` edited `Spec.lean`, `10/68` called `submit_proof`, all rejected by Lean FRO `Comparator` for `sorryAx`).

---

## 2. Benchmark-by-Benchmark Results

### 2.1 HLE-Diamond (`cais/hle-diamond`, Full `1,000 / 1,000`)
- **Methodology & Confidence:** **HIGH.** Exact `1,000`-question official dataset (HF revision `04eeb7efa7e3e4f83a00cbd5ce436a38fd5dda23`), verbatim `SYSTEM_PROMPT`, multimodal base64 PNG embedding, `JUDGE_PROMPT`, `calib_err`, and Wald 95% CI from `centerforaisafety/hle` (`22ed3074`). Inference: `reasoning_effort=max`, `temperature=1.0`, `top_p=0.95`, `max_completion_tokens=131072` (raised after Pilot 30 caught `26.7%` truncation at `65,536`). Dual-graded independently by `Qwen4-35B-A3B-NVFP4` and `Gemma-4-31B-IT-FP8-Dynamic`.
- **Headline Results:**
  - **Overall (Primary Judge `Qwen4-35B`):** **`326 / 1,000 = 32.60% ± 2.91%`** (RMS Calibration Error: `47.94%`)
  - **Secondary Verification Judge (`Gemma-4-31B`):** **`325 / 1,000 = 32.50% ± 2.90%`** (Reasoning `45.00%`, Knowledge `20.00%`)
  - **Inter-Judge Agreement:** **`989 / 1,000 = 98.90%`** (`6` Qwen-only yes, `5` Gemma-only yes) — confirms near-zero judge bias.
- **2×2 Partition × Modality Matrix (`Qwen4-35B`):**

| Partition | Text-Only | Multimodal (Image) | Combined | Vision Penalty |
| :--- | :--- | :--- | :--- | :--- |
| **Reasoning (`n=500`)** | **`51.30%`** (`178/347`) | **`32.03%`** (`49/153`) | **`45.40% ± 4.36%`** (`227/500`) | **`-19.27 pp`** |
| **Knowledge (`n=500`)** | **`21.26%`** (`81/381`) | **`15.13%`** (`18/119`) | **`19.80% ± 3.49%`** (`99/500`) | **`-6.13 pp`** |
| **Total (`n=1,000`)** | **`35.58%`** (`259/728`) | **`24.63%`** (`67/272`) | **`32.60% ± 2.91%`** (`326/1000`) | **`-10.95 pp`** |

- **By Domain Category:** Chess/Logic/Puzzle `54.55%` (`6/11`), Math **`49.19%`** (`121/246`), Computer Science/AI **`42.11%`** (`32/76`), Physics **`40.98%`** (`25/61`), Chemistry `33.77%` (`26/77`), Biology/Medicine `31.15%` (`38/122`), Engineering `29.27%` (`12/41`), Humanities/Social Science **`19.63%`** (`32/163`), Other **`16.75%`** (`34/203`).
- **By Answer Type:** `multipleChoice` `34.80%` (`71/204`) vs `exactMatch` `32.04%` (`255/796`).
- **Token Budget & Efficiency:** `409,134` prompt tokens; `36,383,119` completion tokens (`mean=36,383` tokens/item; correct `mean=35,742`, wrong-stop `mean=32,296`, truncated `131,072`).
- **Pilot 30 Diagnostic (`max_completion_tokens=65536`):** Scored `2/30 = 6.67% ± 8.93%` (`100%` dual-judge agreement) and exposed severe mid-reasoning truncation (`8/30 = 26.7%` hit 65k cap). Raising the cap to `131,072` cut truncation 9× to `3.0%` (`30/1000`).

### 2.2 BioMysteryBench v11 (`Anthropic/BioMysteryBench-full` 90/90 & `preview` 5×5=25)
- **Methodology & Confidence:** **HIGH.** Unmodified official Inspect AI harness (`safer-ai/biomysterybench-inspect` commit `4c7952de`, task `2-B`), all 90 task containers built locally (`localhost/biomystery-full:<id>`, `16G` RAM), `reasoning_effort=max`, `temp=1.0`, `top_p=0.95`, `message_limit=150`, `tool_timeout=600s`, independent transcript+answer+anti-cheating grader `qwen/Qwen4-35B-A3B-NVFP4`.
- **Full 90 / 90 Results (`epochs=1`, 3 disjoint waves: 3 disjoint waves; `0` unscored, `1` HTTP retry across `243.0M` total tokens):**
  - **Overall:** **`49 / 90 = 54.44% (SE ± 5.25%)`**
  - **`human_solvable=yes` (`n=73`):** **`46 / 73 = 63.01% (SE ± 5.65%)`** (`45/45 = 100%` precision on submitted answers; `1` additional task `rechlnhmn1jsmsser` stated the exact correct answer in its transcript at message 150 and was graded `C`; **`0` wrong submitted answers**)
  - **`human_solvable=no` (`n=17`):** **`3 / 17 = 17.65% (SE ± 9.25%)`** (solved: `hb010`, `hb021`, `hb045`; wrong submitted: `hb030`, `hb047`, `hb052`; message-limit: `11`)
  - **Anti-cheating audit:** **`0 / 90` cheating flags** — every trajectory performed genuine bioinformatics data analysis (`4,994` `bash` calls, `29` `python` calls, `51` `submit` calls; mean `112.3` messages/task; `9.45M` new input + `228.84M` cached input + `4.73M` output [`3.49M` reasoning] tokens).
- **Preview 5×5 (`n=25` runs, `epochs=5`, `45.5M` total tokens, `0` retries):**
  - **Overall:** **`16 / 25 = 64.00% (SE ± 9.60%)`**
  - **`human_solvable=yes` (`3×5`):** **`14 / 15 = 93.33%`** (`hb002` `5/5`, `hb020` `5/5`, `recqgsfxqqodhjens` `4/5`)
  - **`human_solvable=no` (`2×5`):** **`2 / 10 = 20.00%`** (`hb035` `2/5` — independently derived `hsa-let-7d-5p` twice; `hb024` `0/5`).
  - Mirrors Anthropic's observation of a reliability gap on hard mysteries (`hb035` solved `2/5` times in Preview, missed `0/1` in Full when hitting message 150 while narrowed to `let-7d-5p / let-7f-5p`).

### 2.3 ARC-AGI-3 (All 25 Official Public Environments — Clean 25/25 Final)
- **Methodology & Confidence:** **HIGH** (exact official `arc-agi==0.9.10` + `arcengine==0.9.3` RHAE scorecard across all 25 public games with **`0 api_error`**; zero-prior multimodal visual-grid agent with 8× upscaled `512×512` PNGs, `150` actions/game, `reasoning_effort=medium`, `max_tokens=32768`; differs from ARC Prize's private semi-private game set & proprietary provider state-compaction adapters).
- **Canonical Clean 25/25 Results (`10` Pass-1 clean + `15` Pass-2 `timeout_s=1800s` clean retries; `0 api_error`):**
  - **Mean Official RHAE:** **`3.20%`** (Pass 1 raw with 15 `300s`-timeout aborts: `2.61%`, **`+0.59 pp`**; best-of-2 sensitivity: `3.74%`)
  - **Levels Cleared:** **`24 / 183 (13.11%)`** across `3,695` actions (`0 / 25` games won; **`18/25` (`72%`)** cleared L1+ [`19/25 = 76%` across both passes]; **`5/25`** cleared L2+ [`vc33` **L3/7 `18.18%`**, `ar25` L2/8 `8.33%`, `s5i5` L2/8 `8.32%`, `tu93` L2/9 `4.82%`, `su15` L2/9 `2.79%`])
  - **Pass 2 Clean Retries Only (`15/15`, `timeout_s=1800s`, `0 api_error`):** Mean RHAE `4.27%` (`18/109` levels); key jumps over Pass 1: `vc33` `1.75% → 18.18%` (L3/7), `s5i5` `2.52% → 8.32%` (L2/8), `cd82` `0.00% → 2.25%` (L1/6), `g50t` `0.00% → 1.76%` (L1/7), `bp35` `0.00% → 0.51%` (L1/9), `sp80` `3.74% → 4.76%`, `su15` `2.22% → 2.79%` (L2/9); stochastic variance drops: `ar25` `16.67% → 8.33%`, `m0r0` `4.76% → 0.00%`.
  - **Clean 25/25 Token Usage & Diagnostics:** `7.78M` prompt tokens, `56.58M` completion tokens (`55.32M` reasoning = `97.8%`), **`556`** `32k` length truncations, `370` `no_change_steps` (`10.0%`), `2` `tool_json_error`, **`0` `api_error`**.
  - **Takeaway:** Completing all 15 clean retries confirms the model sits cleanly at **`3.20%` RHAE** — ~3.8× higher than prior `DeepSeek-V4.1-Flash` (`0.85%` Standard), yet **`-78.0 pp`** behind closed frontier Standard-harness systems (`65–81%`), proving the gap is a true visual-spatial world-model & `32k` overthinking limit rather than a timeout artifact.

### 2.4 FrontierMath Erdős (`LeanOpenProblems`, Full `68 / 68` `bloom_selection`)
- **Methodology & Confidence:** **HIGH (for 30-min closed-book protocol).** Exact unmodified official `epoch-research/LeanOpenProblems` commit `6d71225f`, `formal-conjectures` pin `f5f23b44304b`, official Lean FRO `Comparator` inside Landlock ABI v8, `agent_type=deep`, `-M strict_tools=false`; run across **all `68 / 68` (`100%`)** `bloom_selection` open problems at **`30 min` active budget/problem & `literature=false`** (`39.4` total active working hours; differs from Epoch AI's canonical `$300 / 72h & literature=true` budget).
- **Full 68 / 68 Results** (`pilot5`, `batch2`, `batch3_clean`–`batch12_clean`; `0` errors across all 48 backfill problems):
  - **Score:** **`0 / 68 = 0.0%`**
  - **Proof activity:** **`15 / 68`** edited `Spec.lean` and **`10 / 68`** invoked `submit_proof` (`Erdos89, 172, 213, 371, 406, 508, 672, 714, 1057, 1159`), all rejected by Lean FRO `Comparator` (`Illegal axiom detected: 'sorryAx'`)
  - **Tool activity:** **`2,448`** total tool calls (`2,139` `bash`, `309` other tools including `text_editor`, `memory`, `resources`, `todo_write`, `submit_proof`) — fluent C/Python/SAT/MILP/SymPy/Lean execution
  - **Tokens:** `10.49M` new input + `285.94M` cached input + `10.42M` output (`9.67M` reasoning) = **`306.8M`** total tokens.
- **Note on Protocol Gap:** Even closed frontier models like `Claude Fable 5`, `Claude Opus 5`, `Kimi K3`, and `Grok 4.7` score `0/68` under Epoch's full `$300/72h` budget, while only `GPT-6.2 Astra` (`7/68 = 10.3%`), `Gemini 4 Neon` (`5/68 = 7.4%`), and `GPT-6.1 Sol` (`3/68 = 4.4%`) clear positive scores. Across all `68` open problems (`39.4` active hours), `DeepSeek-V4.1-Flash-1214` repeatedly attempts partial Lean edits (`15/68`) and submissions (`10/68`) without ever eliminating `sorryAx`.

### 2.5 Unavailable Benchmarks (Verified Non-Reproducible Publicly)
- **MysteryMechanism (Vals AI):** HF repo `vals-ai/mysterymechanism` holds only `eval.yaml` + a 2-line stub `tasks.csv`; the 222 sealed mechanisms and interactive probes are proprietary.
- **CritPt v2 (CritPt-Benchmark / Artificial Analysis):** Prompts are open, but ground-truth answers and test harnesses live behind Artificial Analysis's API-key-gated remote evaluator (`/api/v2/critpt/evaluate`).
- **FrontierCode 1.1 / 2.0 (Cognition):** Repositories, private issue specs, and maintainer mergeability rubrics are withheld.

---

## 3. Quantified Failure Mode Analysis (MODEL vs HARNESS / TOOL / ENV)

A strict separation between **MODEL FAILURE** and **HARNESS / TOOL / ENVIRONMENT FAILURE** across all four evaluated benchmarks reveals that **>96% of scored task failures are genuine MODEL FAILURES**, while every harness/environment failure was isolated, diagnosed, and bounded:

| Benchmark | Total Failed / Unsolved | MODEL FAILURES (Quantified) | HARNESS / TOOL / ENV FAILURES (Quantified & Impact) |
| :--- | :--- | :--- | :--- |
| **HLE-Diamond (`1,000`)** | `674 / 1,000` (`67.4%`) | • **Incorrect parametric knowledge (`knowledge` stop-wrong):** `394 / 674` (`58.5%`)<br>• **Incorrect multi-step/visual reasoning (`reasoning` stop-wrong):** `250 / 674` (`37.1%`) — includes `104` multimodal image misses in Reasoning (`68%` miss rate on image reasoning)<br>• **131k-token thinking-budget exhaustion (`length`):** `30 / 674` (`4.5%`) — `28` coherent overthinking (`23` reasoning, `7` knowledge) + `2` repetition degeneration loops<br>• **Overconfidence / miscalibration:** `264 / 674` (`39.2%`) wrong answers stated confidence $\ge 90\%$ (RMS Calib Err `47.94%`)<br>• **Formatting drift (missing `Answer:` header on stop):** `14 / 970` (`1.4%`, still cleanly parsed by judge) | • **API transport error:** `1 / 1,000` (`67c32ff291ad7874b8ccd4f2`) — recovered cleanly via `--retry-api-errors` (`0` remaining)<br>• **Judge JSON parse error (Judge 1):** `1 / 1,000` (`67418f4d1cf0c9eba73432cc`) — confirmed `no` cleanly by Judge 2 (`Gemma-4-31B` `json_schema`), `0` score impact<br>• **Pilot-only `65k` cap truncation:** `8 / 30` (`26.7%`) in Pilot — resolved for Full 1,000 by raising cap to `131,072` |
| **BioMysteryBench Full (`90`)** | `41 / 90` (`45.6%`) | • **Long-horizon pacing / over-verification hitting `message_limit=150` without submitting:** **`38 / 41` (`92.7%`)** — split into `25` incomplete exploration (`16` solvable, `9` unsolved), `12` partial/near-correct progress without submitting (`10` solvable, `2` unsolved — e.g., `hb031` found Norovirus GII, `hb035` narrowed to `let-7d-5p/let-7f-5p`), and `1` wrong/incomplete transcript (`hb016`)<br>• **Incorrect submitted answer:** **`3 / 41` (`7.3%`)** — ALL 3 on `human_solvable=no` (`hb030`, `hb047`, `hb052`); **`0` wrong submitted on `human_solvable=yes`!**<br>• **Cheating / leakage:** `0 / 90` | • **HTTP retry across 243M tokens:** `1` transient retry (recovered)<br>• **Unscored / crashed containers:** `0 / 90`<br>• **Rootless Podman netns teardown warning:** Non-fatal post-scoring container cleanup warning on ~13 exited containers (`0` impact on scores; containers cleaned up) |
| **ARC-AGI-3 (`25` public games)** | `25 / 25` not won (`159 / 183` levels unsolved in clean 25/25) | • **32k-token thinking exhaustion mid-turn (`length_truncation` → `invalid_action`):** **`556`** turns across clean 25/25 (`11–64` turns/game in Pass-2 retries — *single biggest failure mode on complex visual states!*)<br>• **Insufficient visual-spatial world modeling / multi-level planning failure:** Clears L1 on `18/25` (`72%`) games cleanly, reaches L3 on `vc33` (`18.18%`), yet fails to finish any game (`24/183` levels total, `0/25` wins)<br>• **Ineffective / no-op actions (`no_change_steps`):** `370 / 3,695` (`10.0%`)<br>• **Malformed tool JSON (`tool_json_error`):** `2` across `3,695` actions | • **Pass-1 `timeout_s=300s` (`api_error`):** Aborted `15 / 25` Pass-1 games early (`16–103` acts). All `15 / 15` were cleanly re-run at `timeout_s=1800s` (**`0 api_error`** across all 25 games), moving canonical mean only **`+0.59 pp`** (`2.61% → 3.20%`; best-of-2 `3.74%`), proving Pass-1 timeouts did not mask frontier-level game mastery. |
| **FrontierMath Erdős (`68` problems, full)** | `68 / 68` (`100%`) | • **Numerical-search fixation / incomplete proof strategies (`68/68`):** Mostly spent 30-min active budgets writing Python/C/SAT/CAS exploration scripts; `15/68` edited `Spec.lean` and `10/68` invoked `submit_proof`, all rejected by `Comparator` for `sorryAx`.<br>• **Tool-use / sandbox execution:** Strong (`2,139` bash calls, `2,448` total tool calls across `39.4` active hrs) — failure is mathematical reasoning depth, not coding/tool failure. | • **OpenAI-compatible `strict_tools=True` rejection (smoke test only):** Resolved cleanly via Inspect flag `-M strict_tools=false` (`0` benchmark code edited)<br>• **Post-timeout Podman SQLite lock (`pilot5` + `batch2`, `9/68` samples):** Triggered during teardown *after* exhausting `working_limit=1800s` with `0` edits to `Spec.lean`. All `59/68` other samples (`0` errors on all 48 backfill runs) verified 100% cleanly via Lean FRO `Comparator` (`sorryAx`). |

---

## 4. Agent-vs-Reasoning Analysis (Answering the Main Research Question)

> **Core Question:** *"Is DeepSeek 1214 genuinely competitive with frontier closed models in underlying difficult reasoning, or are its largest gains concentrated in agent execution, coding, and computer-use environments?"*

The empirical evidence across all five cognitive axes yields a **clear, quantitative answer**: **DeepSeek-V4.1-Flash-1214's gains are disproportionately concentrated in tool-augmented agent execution and text-only symbolic reasoning, NOT in general frontier reasoning, world-model acquisition, or deep scientific/mathematical discovery.**

1. **Agent Execution & Tool Orchestration (STRONGEST AXIS — Approaching Mid-Frontier):**
   - Across `4,994` bash calls in BioMysteryBench and `2,139` bash calls in LeanOpenProblems, the model reliably inspects messy biological formats (`mzML`, `FASTQ`, `VCF`, `TPM`, `ATAC-seq`, `miRTarBase`), downloads reference genomes/panels, builds custom Python/R/C pipelines, invokes SAT/MILP/CAS solvers, and maintains **`0` hallucinated submissions on 73 human-solvable BioMysteryBench tasks**. Its primary agentic flaw is actually *over-cautious pacing* (`38/41` BioMysteryBench failures were hitting the 150-message limit without committing to `submit()`).
2. **Scientific Reasoning (TOOL-DEPENDENT — Strong When Grounded in Data, Weak Without Tools):**
   - When given a Linux sandbox and raw empirical files (**BioMysteryBench**), it scores **`63.01%`** on human-solvable research tasks and even cracks **`3/17 (17.65%)`** human-unsolved mysteries (`~59%` of Claude Mythos Preview's `~30%`).
   - Stripped of tools (**HLE-Diamond**), Biology/Medicine (`31.15%`), Chemistry (`33.77%`), and Engineering (`29.27%`) lag closed frontier models by 35–45 points.
3. **Expert Knowledge vs. Symbolic Reasoning (SHARP 2.29× SPLIT):**
   - On **HLE-Diamond**, **Text-Only Reasoning (`51.30%`, Math `49.19%`, CS/AI `42.11%`, Physics `40.98%`)** demonstrates real RL-driven symbolic reasoning gains.
   - Yet **Knowledge (`19.80%`, Humanities `19.63%`, Other `16.75%`)** with `55.17%` RMS calibration error exposes the classic capacity limit of a fast/flash-class MoE: high parametric sparsity and poor epistemic uncertainty calibration outside STEM derivations.
4. **Interactive World-Model Acquisition & Multimodal Spatial Reasoning (WEAKEST AXIS — 60–75 pp Behind):**
   - Both **HLE-Diamond Image Reasoning (`-19.27 pp` drop vs text)** and **ARC-AGI-3 (`3.20%` clean RHAE, `0/25` wins)** show the same bottleneck: when rules must be inferred purely from visual state transitions without textual priors or code-execution feedback, DeepSeek-V4.1-Flash-1214 falls into `32,768`-token verbal overthinking spirals (`556` truncations across 25 games) instead of concise spatial hypothesis testing.
5. **Research-Level Mathematical Proof Invention (`0/68` Full `bloom_selection` on FrontierMath Erdős):**
   - Strong sandbox coding cannot substitute for original theorem-proving insight. Across `39.4` active hours and `2,448` tool calls — attempting `Spec.lean` edits on `15/68` problems and `submit_proof` on `10/68` — it never eliminates `sorryAx` or produces a complete verified Lean proof.

**Bottom Line:** `DeepSeek-V4.1-Flash-1214` is an **exceptional open-weight agentic executor and bioinformatics/coding workhorse**, with strong **text-only STEM reasoning (`51.3%` HLE-Diamond Text Reasoning)** — but it does **not** yet close the 25–75 point gap to `Claude Fable 5.2`, `GPT-6.2/6.3 Astra`, and `Gemini 4 Neon` on open-ended frontier reasoning, multimodal world modeling, expert knowledge, or research mathematics.

---

## 5. Reproducibility

All canonical repositories remain **100% unmodified (`git status` clean)**, with exact commit SHAs, dataset revision pins, package freezes, and serving configs recorded in the companion artifact files.

### 5.1 Model & Serving Configuration
- **Weights:** `deepseek-ai/DeepSeek-V4.1-Flash-1214` (`max_model_len=262144`)
- **Model IDs:** `deepseek/DeepSeek-V4.1-Flash-1214`
- **Independent Judges:** `qwen/Qwen4-35B-A3B-NVFP4`, `google/Gemma-4-31B-IT-FP8-Dynamic`
- **Full parameter dump:** [configs.json](./configs.json)
- **Commit SHAs & HF revisions:** [commit_shas.json](./commit_shas.json)

### 5.2 Exact Rerun Commands

```bash
# 1. HLE-Diamond (Full 1,000, dual-judged)
HF_HUB_CACHE=./hf_cache/hub \
HF_DATASETS_CACHE=./hf_cache/datasets \
./envs/hle_diamond/bin/python \
  ./scripts/run_hle_diamond.py \
  --models deepseek/DeepSeek-V4.1-Flash-1214 \
  --judge-model qwen/Qwen4-35B-A3B-NVFP4 \
  --second-judge-model google/Gemma-4-31B-IT-FP8-Dynamic \
  --max-completion-tokens 131072 --reasoning-effort max --temperature 1.0 --top-p 0.95 \
  --concurrency 100 --out-dir ./runs/hle_diamond/full1000

# 2. BioMysteryBench v11 (Full 90/90 via unmodified official Inspect harness)
# (Prerequisite: build 90 images via scripts/build_bmb_full_images.py --build-concurrency 1)
OPENAI_BASE_URL=http://<OPENAI_COMPATIBLE_ENDPOINT>/v1 \
OPENAI_API_KEY=$(cat $OPENAI_API_KEY_FILE) \
./envs/biomysterybench/bin/inspect eval \
  ./repos/biomysterybench-inspect/task.py \
  --model openai-api/custom/deepseek/DeepSeek-V4.1-Flash-1214 \
  --model-role grader=openai-api/custom/qwen/Qwen4-35B-A3B-NVFP4 \
  -T dataset=Anthropic/BioMysteryBench-full -T image_prefix=localhost/biomystery-full \
  --message-limit 150 --reasoning-effort max --temperature 1.0 --top-p 0.95 \
  --epochs 1 --max-connections 30 --max-sandboxes 12

# 3. ARC-AGI-3 (Public 25 Games, Official RHAE Scorecard)
./envs/arc_agi_3/bin/python -u \
  ./scripts/run_arc_agi_3.py \
  --model deepseek/DeepSeek-V4.1-Flash-1214 \
  --max-actions 150 --reasoning-effort medium --max-tokens 32768 --timeout 1800 \
  --concurrency 10 --out-dir ./runs/arc_agi_3/rerun

# 4. FrontierMath Erdős (Epoch AI LeanOpenProblems, unmodified official Inspect task)
LEAN_OPEN_PROBLEMS_IMAGE_NAME=localhost/leanopenproblems \
OPENAI_BASE_URL=http://<OPENAI_COMPATIBLE_ENDPOINT>/v1 \
OPENAI_API_KEY=$(cat $OPENAI_API_KEY_FILE) \
./envs/lean_open_problems/bin/inspect eval \
  ./repos/LeanOpenProblems/apn/task.py@apn_erdos \
  --model openai-api/custom/deepseek/DeepSeek-V4.1-Flash-1214 \
  -M strict_tools=false --sandbox-prebuilt \
  -T subset=bloom_selection -T agent_type=deep -T literature=false \
  --working-limit 1800 --reasoning-effort max --temperature 1.0 --top-p 0.95
```

---

## 6. Artifact Index

- **Structured Results Table (CSV):** [results.csv](./results.csv)
- **Full Report (Markdown):** [summary.md](./summary.md)
- **Inference & Harness Configs:** [configs.json](./configs.json)
- **Canonical Repo SHAs & Dataset Pins:** [commit_shas.json](./commit_shas.json)
- **Raw Outputs, Predictions, Judge Logs & Full Trajectories:**
  - **HLE-Diamond (Aggregated Breakdown, anti-contamination safe):** [data/hle_diamond_breakdown.json](./data/hle_diamond_breakdown.json)
  - **BioMysteryBench (Aggregated Breakdown, anti-contamination safe):** [data/biomysterybench_breakdown.json](./data/biomysterybench_breakdown.json)
  - **ARC-AGI-3 (Per-Game Public Scorecard CSV):** [data/arc_agi_3_per_game.csv](./data/arc_agi_3_per_game.csv)
  - **FrontierMath Erdős (Per-Problem Public Log CSV):** [data/frontiermath_erdos_per_problem.csv](./data/frontiermath_erdos_per_problem.csv)
- **Evaluation Scripts:** [run_hle_diamond.py](./scripts/run_hle_diamond.py), [run_arc_agi_3.py](./scripts/run_arc_agi_3.py), [build_bmb_full_images.py](./scripts/build_bmb_full_images.py)
