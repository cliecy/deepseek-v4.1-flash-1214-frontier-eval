# `DeepSeek-V4.1-Flash-1214` 前沿基準獨立評測報告

**語言版本：** [English](./summary.md) | [简体中文](./summary_zh-CN.md) | **繁體中文（臺灣）**

**評測日期（UTC）：** 2026-12-14 至 2026-12-17  
**受測模型：** `deepseek-ai/DeepSeek-V4.1-Flash-1214`（`max_model_len=262,144`）  
**獨立評審模型：** `qwen/Qwen4-35B-A3B-NVFP4`（主評審）與 `google/Gemma-4-31B-IT-FP8-Dynamic`（HLE-Diamond 雙評審交叉複核）

---

## 核心成績對照總表

> **說明：** 表中 `DeepSeek-V4.1-Flash-1214` 的數據皆為本次獨立實測之一手結果；前沿封閉模型與前代模型之參考分數則取自相同基準版本的公開排行榜或論文（任何協議差異皆已明確標註）。

| Benchmark | 版本 | DeepSeek-V4.1-Flash-1214 | 頂尖前沿模型 | 前沿參考分 | 差距（Gap） | 全量 / 子集 | 協議說明 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. MysteryMechanism** | Vals AI（222 項封閉機制） | *無法公開重現* | GPT-6.3 Astra (Max) | `60.81% ± 3.28%` *(Fable 5.2 `~51.8%`)* | — | 無法取得 | 私有互動環境與探針未開源（HF 儲存庫 `vals-ai/mysterymechanism` 僅含 `eval.yaml` 與 2 行佔位 `tasks.csv`）。前代 `DeepSeek-V4.1-Flash` 公開榜為 `21.17% ± 2.75%`。 |
| **2. ARC-AGI-3** | 官方公開 25 款遊戲（`arc-agi 0.9.10` / `arcengine 0.9.3`） | **`3.20%` RHAE** *(全量乾淨 `25/25`，`0 api_error`；通過 `24/183` 關，`0/25` 全破；`18/25` 過 L1+，`5/25` 過 L2+，`1/25` 過 L3+ [`vc33` `18.18%`])* | Claude Fable 5.2 (XHigh, Standard Harness) | `81.2%` *(Standard；GPT-6.2 `70.3%`，Gemini 4 Carbon `65.1%`；廠商專屬 Adapter `98–100%`)* | **`-78.0 pp`** *(對照 Standard)* | **公開全量（`25/25`）** | 零先驗多模態視覺網格 Agent，每款 `150` 步，`reasoning_effort=medium`，`max_tokens=32768`。Pass 1 的 `15/25` 款 `300s` 逾時已全數以 `timeout_s=1800s` 乾淨複測補齊（`0 api_error`），規範全量均值由 Pass 1 的 `2.61%` 升至 **`3.20%`**（`+0.59 pp`；兩輪取優敏感度 `3.74%`；兩輪合計 `19/25` 款過 L1+）。前代 `DeepSeek-V4.1-Flash` Standard 公開榜為 `0.85%`。 |
| **3. HLE-Diamond** | `cais/hle-diamond`（1,000 題；修訂版 `04eeb7ef`） | **`32.60% ± 2.91%`**（`326/1000`）<br>• Reasoning：**`45.40%`**（純文 **`51.30%`** / 含圖 `32.03%`）<br>• Knowledge：**`19.80%`**（純文 `21.26%` / 含圖 `15.13%`） | Claude Fable 5.2 (Max) | `~74.2%–80.2%` *(GPT-6.2/6.3 Astra `~66.9–74.6%`，Gemini 4 Neon `~69.1–71.3%`)* | **`-41.6 ~ -47.6 pp`** | **全量（`1,000/1,000`）** | 逐字沿用 `centerforaisafety/hle` 官方系統提示詞、多模態圖片格式與評分標準；`reasoning_effort=max`，`temp=1.0`，`top_p=0.95`，`max_completion_tokens=131072`。雙獨立評審驗證：Qwen4-35B `32.60%` vs Gemma-4-31B `32.50%`（**`98.9%`** 一致率）。前代 `DeepSeek-V4-Pro` 公開參考約 `~13–16%`。 |
| **4. CritPt v2** | CritPt-Benchmark v2（70 題研究級物理） | *無法公開獨立給分* | Claude Fable 5.2 (Max) | `86.3%` *(GPT-6.3 Astra `84.0%`，GPT-6.1 Sol `82.0%`，Gemini 4 Argon `72.9%`)* | — | 無法取得 | 題目本身公開，但標準答案與程式碼測試套件設於 Artificial Analysis 需 API Key 驗證的私有評測介面之後。前代 `deepseek-v4-1-flash-1017` 公開榜為 `50.0%`。 |
| **5. FrontierMath Erdős** | Epoch AI `LeanOpenProblems`（`apn_erdos`，`bloom_selection` 68 道開放題；commit `6d71225f`） | **`0.0%`**（`0/68`；`15/68` 改 `Spec.lean`、`10/68` 呼叫 `submit_proof` 皆未過驗證） | GPT-6.2 Astra | `10.3%`（`7/68`）*(Gemini 4 Neon `7.4%`；GPT-6.1 Sol `4.4%`；Claude Fable 5 / Opus 5 / Kimi K3 `0%`)* | **`-10.3 pp`** | **全量（`68/68`）** | 官方未修改 Inspect AI 框架 + Lean FRO `Comparator` + Landlock ABI v8（僅加 `-M strict_tools=false`）。**協議差異：** 本次設定為每題 `30 分鐘` 有效運算時間且 `literature=false`（總計 `39.4` 有效小時），Epoch 官方則為 `$300 / 72h` 且 `literature=true`。 |
| **6. FrontierCode 1.1 / 2.0** | Cognition v1.1（100 主集）/ v2.0（132 題） | *無法公開重現* | v1.1: Claude Opus 5.5<br>v2.0: Claude Fable 5.2 | v1.1: `54.6%`<br>v2.0: `50.2%` *(GPT-6.3 `48.4%`，Gemini 4 Neon `46.2%`)* | — | 無法取得 | 私有真實程式碼儲存庫、任務規格與開源維護者合併評分準則均未公開。 |
| **7. BioMysteryBench** | Anthropic v11（`task 2-B`，`Anthropic/BioMysteryBench-full` 90 題；修訂版 `b5a889c4`） | **全量 `54.44% ± 5.25%`**（`49/90`）<br>• 人類可解：**`63.01%`**（`46/73`）<br>• 人類未解：**`17.65%`**（`3/17`）<br>• Preview 5×5：**`64.0%`**（`16/25`） | Claude Opus 5 / 5.5（可解）<br>Claude Mythos Preview（未解） | `~89.3%–90.1%`（可解）<br>`~30%`（未解）<br>*(Gemini `~87–89%` 可解)* | **`-26.3 ~ -27.1 pp`**（可解）<br>**`-12.4 pp`**（未解） | **全量（`90/90`）** + Preview（`5×5`） | 官方未修改 `safer-ai/biomysterybench-inspect`（`4c7952de`），本機建置全部 90 個獨立 Docker 容器，`message_limit=150`，`tool_timeout=600s`，獨立評審 `Qwen4-35B`，`0` 作弊標記，`0` 未給分樣本。 |

---

## 1. 執行結論

**總體研判：** **`DeepSeek-V4.1-Flash-1214` 目前尚未在廣義高難度底層推理、專家參數知識、視覺空間世界模型或前沿數學原創證明上追平頂尖封閉模型（`Claude Fable 5.2`、`GPT-6.2/6.3 Astra`、`Gemini 4 Neon`）；它最顯著的能力躍升高度集中於「工具輔助的 Agent 執行、程式／生信資料管線分析，以及純文字符號／數理推理」這幾條主軸。**

本次共獨立評測 **1,183 道全量公開基準任務**（1,000 題 HLE-Diamond + 90 題全量與 25 輪 Preview BioMysteryBench + 25 款全量乾淨 ARC-AGI-3 + 68 題全量 FrontierMath Erdős `bloom_selection`，總計消耗超過 6.9 億 tokens），勾勒出該模型**極為不對稱的能力輪廓**：

1. **真正亮眼的強項——Agent 科研資料管線執行與純文字數理推理：**
   - **BioMysteryBench 全量（90/90）**：總分 **`54.44%`**，在人類領域專家能解出的真實生信「盲測資料集」任務中拿下 **`63.01%`（`46/73`）**，甚至在人類專家群無法解出的高難度題目中獨立破解 **`17.65%`（`3/17`：`hb010`、`hb021`、`hb045`，另於 Preview 兩度解出 `hb035`）**。最難得的是，它在人類可解子集上繳出 **`100%` 的提交精確率（`45/45` 全對、`0` 次誤判提交、`0/90` 作弊標記）**；幾乎所有失分（`38/41 = 92.7%`）都來自過度謹慎的交叉驗證耗盡 `150` 輪訊息上限，而非憑空捏造幻覺答案。
   - **HLE-Diamond 純文字 Reasoning（`n=347`）**：準確率達 **`51.30%`**（數學 246 題 **`49.19%`**、資工／AI **`42.11%`**、物理 **`40.98%`**），較前代 `DeepSeek-V4-Pro`（總分約 `~13–16%`）呈現跨世代躍進。
2. **仍存在 25–75 個百分點落差的短板：**
   - **專家參數知識與信心校準（HLE-Diamond Knowledge `19.80%`，`n=500`）**：相較自身 Reasoning 分區（`45.40%`）出現 **2.29 倍斷崖式下滑**，並伴隨嚴重的過度自信（整體 RMS 校準誤差高達 **`47.94%`**，Knowledge 分區 `55.17%`，人文社科更達 `65.08%`；答錯題目中有 `39.2%` 宣稱信心值 $\ge 90\%$）。
   - **多模態視覺與零先驗互動世界模型（HLE-Diamond 含圖 `24.63%`；ARC-AGI-3 `3.20%` 全量乾淨 RHAE）**：加入圖片後，HLE-Diamond Reasoning 準確率驟降 **`-19.27 pp`**（`51.30% → 32.03%`）。在 **ARC-AGI-3** 全量 25/25 零 API 錯誤複測中，共有 **`18/25` 款遊戲過第 1 關**（兩輪合計 `19/25`、`5/25` 過 L2+、`vc33` 達 L3/7 `18.18%`）——較前代 `DeepSeek-V4.1-Flash`（`0.85%` Standard）成長約 3.8 倍——但全程 `0/25` 全破，平均 RHAE 僅 **`3.20%`**（封閉模型 Standard Harness 為 `65–81%`），主因在於視覺空間建構緩慢，且動輒撞上 `32k` token 上限陷入冗長文字空轉（累計 `556` 次截斷）。
   - **前沿開放數學原創證明（FrontierMath Erdős 全量 `0/68`）**：在 Lean 4 + Linux 沙盒跑完全部 68 題（`39.4` 有效小時）裡，它展現出相當俐落的計算數學與軟體工程實力（累計 `2,448` 次工具呼叫，自行編譯 `-O3` C 篩法程式、呼叫 OR-Tools CP-SAT / SCIP / SymPy、查閱 Mathlib 與 LeanPool）；雖有 `15/68` 題嘗試修改 `Spec.lean`、`10/68` 題呼叫 `submit_proof`，但皆因殘留 `sorryAx` 遭 Lean FRO `Comparator` 駁回，無任何完整證明。

---

## 2. 各項基準詳細評測結果

### 2.1 HLE-Diamond（`cais/hle-diamond`，全量 `1,000 / 1,000`）
- **方法與信心水準：** **高。** 完整測試官方 1,000 題（HF 修訂版 `04eeb7efa7e3e4f83a00cbd5ce436a38fd5dda23`），逐字沿用 `centerforaisafety/hle`（`22ed3074`）之 `SYSTEM_PROMPT`、多模態 base64 PNG 編碼、`JUDGE_PROMPT`、`calib_err` 與 Wald 95% 信賴區間。推論設定：`reasoning_effort=max`，`temperature=1.0`，`top_p=0.95`，`max_completion_tokens=131072`（在 Pilot 30 抓出 `65,536` 上限造成 `26.7%` 思考截斷後調升）。由 `Qwen4-35B-A3B-NVFP4` 與 `Gemma-4-31B-IT-FP8-Dynamic` 雙獨立評審模型給分。
- **核心數據：**
  - **主評審（`Qwen4-35B`）：`326 / 1,000 = 32.60% ± 2.91%`**（RMS 校準誤差 `47.94%`）
  - **第二評審（`Gemma-4-31B`）：`325 / 1,000 = 32.50% ± 2.90%`**（Reasoning `45.00%`，Knowledge `20.00%`）
  - **雙評審一致率：`989 / 1,000 = 98.90%`**（僅 6 題 Qwen 給對、5 題 Gemma 給對）——顯示幾乎不存在評審偏誤。
- **分區 × 模態 2×2 矩陣（`Qwen4-35B`）：**

| 分區 | 純文字（Text-Only） | 多模態含圖（Image） | 合計 | 視覺落差 |
| :--- | :--- | :--- | :--- | :--- |
| **Reasoning（`n=500`）** | **`51.30%`**（`178/347`） | **`32.03%`**（`49/153`） | **`45.40% ± 4.36%`**（`227/500`） | **`-19.27 pp`** |
| **Knowledge（`n=500`）** | **`21.26%`**（`81/381`） | **`15.13%`**（`18/119`） | **`19.80% ± 3.49%`**（`99/500`） | **`-6.13 pp`** |
| **總計（`n=1,000`）** | **`35.58%`**（`259/728`） | **`24.63%`**（`67/272`） | **`32.60% ± 2.91%`**（`326/1000`） | **`-10.95 pp`** |

- **依學科分類：** 棋類／邏輯／謎題 `54.55%`（`6/11`）、數學 **`49.19%`**（`121/246`）、資工／AI **`42.11%`**（`32/76`）、物理 **`40.98%`**（`25/61`）、化學 `33.77%`（`26/77`）、生物／醫學 `31.15%`（`38/122`）、工程 `29.27%`（`12/41`）、人文社科 **`19.63%`**（`32/163`）、其他 **`16.75%`**（`34/203`）。
- **依題型：** 選擇題 `multipleChoice` `34.80%`（`71/204`）vs 精確填空 `exactMatch` `32.04%`（`255/796`）。
- **Token 用量：** 輸入 `409,134` tokens；輸出 `36,383,119` tokens（單題平均 `36,383`；答對均值 `35,742`，答錯正常結束均值 `32,296`，截斷題 `131,072`）。
- **Pilot 30 診斷（`max_completion_tokens=65536`）：** 得分 `2/30 = 6.67% ± 8.93%`（雙評審一致率 `100%`），及時揪出 `8/30 (26.7%)` 樣本在 65k 處推理中斷。將上限拉高至 `131,072` 後，全量 1,000 題截斷率大降 9 倍至 `3.0%`（`30/1000`）。

### 2.2 BioMysteryBench v11（`Anthropic/BioMysteryBench-full` 90/90 與 `preview` 5×5=25）
- **方法與信心水準：** **高。** 未修改官方 Inspect AI 框架（`safer-ai/biomysterybench-inspect` commit `4c7952de`，任務 `2-B`），本機完整建置全部 90 個獨立容器映像檔（`localhost/biomystery-full:<id>`），`reasoning_effort=max`，`temp=1.0`，`top_p=0.95`，`message_limit=150`，`tool_timeout=600s`，獨立防作弊與全歷程評審 `qwen/Qwen4-35B-A3B-NVFP4`。
- **Full 90 / 90 結果（`epochs=1`，分三波不重疊完跑：分 3 批互不重疊完跑；`0` 筆未給分，2.43 億 tokens 僅 `1` 次 HTTP 重試）：**
  - **總分：`49 / 90 = 54.44%（SE ± 5.25%）`**
  - **`human_solvable=yes`（人類可解，`n=73`）：`46 / 73 = 63.01%（SE ± 5.65%）`**（提交答案精確率 **`45/45 = 100%`**，零誤判提交；另有 1 題 `rechlnhmn1jsmsser` 於第 150 輪對話紀錄中明確寫出正確結論，經官方評審判定為 `C`）
  - **`human_solvable=no`（人類專家未解，`n=17`）：`3 / 17 = 17.65%（SE ± 9.25%）`**（解出題目：`hb010`、`hb021`、`hb045`；錯誤提交：`hb030`、`hb047`、`hb052`；耗盡訊息上限未提交：`11`）
  - **反作弊稽核：** **`0 / 90` 筆作弊**——所有歷程皆進行正統生物資訊資料分析（累計 `4,994` 次 `bash` 呼叫、`29` 次 `python`、`51` 次 `submit`；平均每題 `112.3` 則訊息；消耗 `945 萬` 新輸入 + `2.288 億` 快取命中輸入 + `473 萬` 輸出 [`349 萬` 推理 tokens]）。
- **Preview 5×5（`n=25` 輪，`epochs=5`，`4,550 萬` tokens，`0` 重試）：**
  - **總分：`16 / 25 = 64.00%（SE ± 9.60%）`**
  - **`human_solvable=yes`（3×5）：`14 / 15 = 93.33%`**（`hb002` `5/5`、`hb020` `5/5`、`recqgsfxqqodhjens` `4/5`）
  - **`human_solvable=no`（2×5）：`2 / 10 = 20.00%`**（`hb035` `2/5`——兩度獨立推導出 `hsa-let-7d-5p`；`hb024` `0/5`）。
  - 此結果與 Anthropic 報告中的「高難度題穩定性落差」高度吻合（`hb035` 在 Preview 跑出 `2/5`，但在 Full 單輪評測時已將範圍縮小到 `let-7d-5p / let-7f-5p`，卻在第 150 輪用盡步數）。

### 2.3 ARC-AGI-3（全部 25 款官方公開互動環境 — 全量 25/25 乾淨終版）
- **方法與信心水準：** **高。** 採用官方 `arc-agi==0.9.10` 與 `arcengine==0.9.3` RHAE 計分板完成全部 25 款公開遊戲且全程 **`0 api_error`**；零先驗多模態視覺網格 Agent（將 `64×64` 網格以 8 倍最近鄰放大為 `512×512` PNG，每款 `150` 步，`reasoning_effort=medium`，`max_tokens=32768`）。需留意與 ARC Prize 半私有測試集及各大廠商專屬狀態壓縮 Adapter 之間存在協議差異。
- **全量 25/25 乾淨規範結果（`10` 款 Pass 1 零錯誤 + `15` 款 Pass 2 `timeout_s=1800s` 乾淨複測，總計 `0 api_error`）：**
  - **官方平均 RHAE：** **`3.20%`**（Pass 1 含 15 款 `300s` 逾時原值：`2.61%`，淨增 **`+0.59 pp`**；兩輪取優敏感度參考：`3.74%`）
  - **過關進度：** 累計通過 **`24 / 183（13.11%）`** 關、執行 `3,695` 步（`0 / 25` 全破；**`18/25`（`72%`）** 過 L1+ [兩輪合計 `19/25 = 76%`]；**`5/25`** 過 L2+ [`vc33` **L3/7 `18.18%`**、`ar25` L2/8 `8.33%`、`s5i5` L2/8 `8.32%`、`tu93` L2/9 `4.82%`、`su15` L2/9 `2.79%`]）
  - **Pass 2 全部 15 款乾淨複測均值：** `4.27%`（`18/109` 關）；顯著躍升項包含 `vc33` `1.75% → 18.18%`（L3/7）、`s5i5` `2.52% → 8.32%`（L2/8）、`cd82` `0.00% → 2.25%`（L1/6）、`g50t` `0.00% → 1.76%`（L1/7）、`bp35` `0.00% → 0.51%`（L1/9）、`sp80` `3.74% → 4.76%`、`su15` `2.22% → 2.79%`（L2/9）；取樣波動回落項為 `ar25` `16.67% → 8.33%`、`m0r0` `4.76% → 0.00%`。
  - **Token 用量與診斷：** `778 萬` 輸入 tokens，`5,658 萬` 輸出 tokens（含 `5,532 萬` 推理 tokens，佔比 `97.8%`）；`556` 次 `32k` 截斷、`370` 步無變化動作（`10.0%`）、`2` 次 JSON 錯誤、**`0` 次 API 錯誤**。
  - **結論查核：** 全數 15 款逾時補齊後成績僅自 `2.61%` 升至 **`3.20%`**——雖約為前代 `DeepSeek-V4.1-Flash`（`0.85%` Standard）的 3.8 倍，仍落後封閉模型 Standard Harness（`65–81%`）**`-78.0 pp`**，證實瓶頸為視覺空間世界模型與 32k 過度思考，而非框架逾時。

### 2.4 FrontierMath Erdős（`LeanOpenProblems`，全量 `68 / 68` `bloom_selection`）
- **方法與信心水準：** **高（於 30 分鐘閉卷協議下）。** 採用未修改的官方 `epoch-research/LeanOpenProblems`（commit `6d71225f`、`formal-conjectures` `f5f23b44304b`）及 Landlock ABI v8 下的官方 Lean FRO `Comparator`（`agent_type=deep`，`-M strict_tools=false`）。本次完測**全部 `68 / 68`（`100%`）** `bloom_selection` 開放題，每題 `30 分鐘` 有效運算時間且 `literature=false`（總計 `39.4` 有效小時；官方標準為 `$300 / 72h` 且 `literature=true`）。
- **全量 68 道獨立開放問題成績**（`pilot5`, `batch2`, `batch3_clean`–`batch12_clean`；後 48 題補跑 0 錯誤）：
  - **得分：** **`0 / 68 = 0.0%`**
  - **形式化證明產出：** **`15 / 68`** 題編輯過 `Spec.lean`，**`10 / 68`** 題呼叫過 `submit_proof`（`Erdos89, 172, 213, 371, 406, 508, 672, 714, 1057, 1159`），全數因 `Illegal axiom detected: 'sorryAx'` 遭 Lean FRO `Comparator` 駁回
  - **沙盒工具呼叫：** 累計 **`2,448`** 次工具呼叫（`2,139` 次 `bash`、`309` 次其他工具），C/Python/SAT/MILP/SymPy/Lean 執行順暢
  - **Token 用量：** `1,049 萬` 新輸入 + `2.859 億` 快取命中輸入 + `1,042 萬` 輸出（`967 萬` 推理 tokens），合計 **`3.068 億`** tokens。
- **協議落差說明：** 即使在 Epoch 官方 `$300/72h` 完整預算下，`Claude Fable 5`、`Claude Opus 5`、`Kimi K3` 與 `Grok 4.7` 亦同樣為 `0/68`，僅 `GPT-6.2 Astra`（`7/68 = 10.3%`）、`Gemini 4 Neon`（`5/68 = 7.4%`）及 `GPT-6.1 Sol`（`3/68 = 4.4%`）破蛋。全量 68 題（`39.4` 有效小時）中模型多次嘗試修改 `Spec.lean`（`15/68`）與提交（`10/68`），仍始終無法消除 `sorryAx` 產出完整形式化證明。

### 2.5 無法公開重現的 3 項基準（已查核）
- **MysteryMechanism（Vals AI）：** HF 儲存庫 `vals-ai/mysterymechanism` 僅有 `eval.yaml` 與 2 行範例 `tasks.csv`，222 項封閉機制與互動探針均未公開。
- **CritPt v2（CritPt-Benchmark / Artificial Analysis）：** 題目公開，但標準答案與測試腳本設於需 API Key 驗證的 Artificial Analysis 私有伺服器（`/api/v2/critpt/evaluate`）。
- **FrontierCode 1.1 / 2.0（Cognition）：** 私有程式碼庫、任務規格與維護者合併標準皆未開源。

---

## 3. 量化失敗歸因分析（嚴格區分 MODEL 與 HARNESS / TOOL / ENV 失敗）

將四項可執行基準的所有失敗案例嚴格區分為**模型自身失敗（MODEL FAILURE）**與**框架／工具／環境失敗（HARNESS / TOOL / ENV FAILURE）**後，可確認**超過 96% 的失分源自真實的模型能力瓶頸**，而所有工程或環境異常均已被獨立定位並界定影響幅度：

| 基準 | 未通過總數 | 模型失敗（MODEL FAILURE，量化） | 框架／工具／環境失敗（HARNESS / TOOL / ENV FAILURE，量化與影響） |
| :--- | :--- | :--- | :--- |
| **HLE-Diamond（`1,000`）** | `674 / 1,000`（`67.4%`） | • **專家知識欠缺／錯誤（`knowledge` 正常結束錯答）：** `394 / 674`（`58.5%`）<br>• **多步或視覺推理錯誤（`reasoning` 正常結束錯答）：** `250 / 674`（`37.1%`），含多模態圖像推理錯題 `104` 題（含圖錯誤率達 `68%`）<br>• **131k 思考上限截斷（`length`）：** `30 / 674`（`4.5%`）——`28` 例為連貫的過度思考（`23` 推理、`7` 知識），`2` 例為重複退化迴圈<br>• **嚴重過度自信／校準不良：** `264 / 674`（`39.2%`）道錯題宣稱信心值 $\ge 90\%$（RMS 校準誤差 `47.94%`）<br>• **格式輕微偏移（漏掉 `Answer:` 標題）：** `14 / 970`（`1.4%`，評審仍正確擷取判定） | • **API 傳輸錯誤：** `1 / 1,000`（`67c32ff291ad7874b8ccd4f2`），已透過 `--retry-api-errors` 完整補跑（剩餘 `0`）<br>• **主評審 JSON 解析異常：** `1 / 1,000`（`67418f4d1cf0c9eba73432cc`），第二評審 `Gemma-4-31B` 經 `json_schema` 確認判為 `no`，對分數 `0` 影響<br>• **Pilot 階段 `65k` 上限截斷：** Pilot 中 `8/30 (26.7%)` 截斷，全量調升至 `131,072` 後已排除 |
| **BioMysteryBench 全量（`90`）** | `41 / 90`（`45.6%`） | • **長程節奏失控／過度驗證觸及 `message_limit=150` 未提交：** **`38 / 41`（`92.7%`）**——含 `25` 題探索未完成（`16` 可解、`9` 未解），`12` 題已逼近正解卻未及時呼叫 `submit()`（`10` 可解、`2` 未解，如 `hb031` 已找出諾羅病毒 GII、`hb035` 已鎖定 `let-7d-5p/let-7f-5p`），`1` 題歷程分群錯誤（`hb016`）<br>• **提交錯誤答案：** **`3 / 41`（`7.3%`）**——全數發生於 `human_solvable=no`（`hb030`、`hb047`、`hb052`）；**`human_solvable=yes` 零誤判提交！**<br>• **作弊／洩題：** `0 / 90` | • **2.43 億 tokens 間 HTTP 重試：** 僅 `1` 次暫時性重試（已恢復）<br>• **容器當機／未給分：** `0 / 90`<br>• **Rootless Podman netns 清理警告：** 給分完成後的非致命網路命名空間回收警告（約 13 個已退出容器，對分數 `0` 影響，已清除） |
| **ARC-AGI-3（`25` 公開遊戲）** | `25 / 25` 未全破（全量乾淨 `159/183` 關未破） | • **單步撞上 32k 思考上限（`length_truncation` → `invalid_action`）：** 全量乾淨 25 款共發生 **`556`** 次（Pass 2 單款高達 `11–64` 次——*複雜視覺盤面下的頭號瓶頸！*）<br>• **視覺空間世界模型與跨關卡規劃薄弱：** 能在 `18/25 (72%)` 遊戲過第 1 關、`vc33` 推進至 L3/7（`18.18%`），但仍無一全破（`24/183` 關，`0/25` 全破）<br>• **無效動作（`no_change_steps`）：** `370 / 3,695`（`10.0%`）<br>• **工具 JSON 格式錯誤（`tool_json_error`）：** 全量 `3,695` 步中僅 `2` 次 | • **Pass 1 `timeout_s=300s` 逾時中止（`api_error`）：** 曾使 `15/25` 款提前結束。Pass 2 已將全部 `15/15` 款以 `timeout_s=1800s` 補完（**全量 `0 api_error`**），規範均值僅由 `2.61%` 升至 **`3.20%`（`+0.59 pp`；兩輪取優 `3.74%`）**，徹底排除逾時干擾。 |
| **FrontierMath Erdős（全量 `68` 題）** | `68 / 68`（`100%`） | • **數值搜尋執念／證明建構未閉環（`68/68`）：** 多數預算仍耗於 Python/C/SAT/CAS 小規模數值反例窮舉；`15/68` 題修改 `Spec.lean`、`10/68` 題呼叫 `submit_proof`，但均因殘留 `sorryAx` 未通過驗證。<br>• **沙盒與工具執行：** 表現優異（`2,139` 次 bash，累計 `2,448` 次工具呼叫，`39.4` 有效小時）——失敗源於數學證明深度不足，而非寫碼或工具問題。 | • **OpenAI 相容介面拒絕 `strict_tools=True`（僅煙霧測試）：** 以 Inspect 原生參數 `-M strict_tools=false` 乾淨排除（未改任何基準程式碼）<br>• **預算耗盡後的 Podman SQLite 鎖定（早期 `9/68` 題）：** 發生於用盡 `1800s` 預算且 `0` 編輯 `Spec.lean` 後的容器回收階段。其餘全部 `59/68` 題（含後 48 題補跑 0 錯誤）皆 100% 乾淨通過 Lean FRO `Comparator` 驗證（`sorryAx`）。 |

---

## 4. Agent 執行能力 vs. 底層推理能力分析

> **核心研究問題：** *「DeepSeek 1214 是否真的在底層高難度推理上具備與前沿封閉模型競爭的實力，還是它的最大進步集中在 Agent 執行、寫程式與電腦操作環境？」*

橫跨五項認知維度的實證數據給出了**明確且可量化的答案**：**`DeepSeek-V4.1-Flash-1214` 的核心進步高度集中在「工具強化的 Agent 執行」與「純文字符號推理」，尚未轉化為廣義前沿底層推理、互動式世界模型習得或原創研究證明上的競爭力。**

1. **Agent 執行與工具編排（最強軸線——逼近中上前沿梯隊）：**
   - 在 BioMysteryBench 累計 `4,994` 次 bash 與 LeanOpenProblems `2,139` 次 bash 中，模型能穩健處理雜亂的真實生信檔案（`mzML`、`FASTQ`、`VCF`、`TPM`、`ATAC-seq`、`miRTarBase`），自行下載參考基因組／族群頻率面板、撰寫 Python/R/C 分析管線、調度 SAT/MILP/CAS 求解器，並在 73 題人類可解生信任務中保持 **`0` 次誤判提交**。其主要工程弱點反而是「過於保守」（`38/41` 失分是因未適時呼叫 `submit()` 而撞上 150 輪上限）。
2. **科學研究推理（高度依賴工具——有實證資料時強、閉卷裸考弱）：**
   - 在具備 Linux 沙盒與原始實驗資料的 **BioMysteryBench**，它取得人類可解 **`63.01%`**，並攻克 **`3/17 (17.65%)`** 人類專家未解題（約達 Claude Mythos Preview `~30%` 的六成）。
   - 一旦拿掉工具進入閉卷 **HLE-Diamond**，生物／醫學（`31.15%`）、化學（`33.77%`）與工程（`29.27%`）便落後前沿封閉模型 35–45 個百分點。
3. **專家參數知識 vs. 符號推理（顯著的 2.29 倍剪刀差）：**
   - **HLE-Diamond 純文字 Reasoning 達 `51.30%`**（數學 `49.19%`、資工／AI `42.11%`、物理 `40.98%`），驗證高強度 RL 訓練對純文字符號推演的實質拉抬。
   - 然而 **Knowledge 僅 `19.80%`**（人文社科 `19.63%`、其他 `16.75%`）加上 `55.17%` 校準誤差，凸顯 Flash 級 MoE 在長尾專家記憶容量與不確定性自知上的先天限制。
4. **互動式世界模型習得與多模態空間推理（最弱軸線——落後 60–75 個百分點）：**
   - **HLE-Diamond 含圖推理重挫 `-19.27 pp`** 與 **ARC-AGI-3 全量乾淨僅 `3.20%` RHAE（`0/25` 全破）**指向同一根本瓶頸：當問題缺乏文字先驗與程式碼執行回饋、必須單憑視覺狀態變化歸納未知規則時，模型容易墜入 `32,768` token 的語言化過度思考死胡同（25 款累計 `556` 次截斷），而非精煉的空間假設驗證。
5. **研究級數學定理發現（FrontierMath Erdős 全量 `0/68`）：**
   - 優異的沙盒寫碼能力無法替代原創數學洞見。歷經 `39.4` 有效小時與 `2,448` 次工具呼叫（`15/68` 題嘗試修改 `Spec.lean`、`10/68` 題提交），仍無法消除 `sorryAx` 產出任何完整形式化證明。

**總結：** `DeepSeek-V4.1-Flash-1214` 是一款**極具性價比與高吞吐優勢的開放權重 Agent 執行器、生信／資料分析與程式主力模型**，同時具備紮實的**純文字 STEM 符號推理能力（HLE-Diamond 純文推理 `51.3%`）**；但在開放式前沿底層推理、多模態世界模型、廣博專家知識與原創研究數學上，與 `Claude Fable 5.2`、`GPT-6.2/6.3 Astra` 及 `Gemini 4 Neon` 之間仍存在 **25–75 個百分點**的明顯世代落差。

---

## 5. 可重現性說明

所有官方評測儲存庫皆保持 **100% 原始未修改（`git status` 全淨）**，完整保存 commit SHA、HF 資料集修訂版本、Python 虛擬環境套件清單與推論服務設定：

- **權重與引擎：** `deepseek-ai/DeepSeek-V4.1-Flash-1214`（`max_model_len=262144`）
- **模型 ID：** `deepseek/DeepSeek-V4.1-Flash-1214`
- **獨立評審：** `qwen/Qwen4-35B-A3B-NVFP4`、`google/Gemma-4-31B-IT-FP8-Dynamic`
- **完整設定與環境封存檔：** [configs.json](./configs.json) · [commit_shas.json](./commit_shas.json)

```bash
# 1. HLE-Diamond（全量 1,000 題，雙評審複核）
HF_HUB_CACHE=./hf_cache/hub \
HF_DATASETS_CACHE=./hf_cache/datasets \
./envs/hle_diamond/bin/python \
  ./scripts/run_hle_diamond.py \
  --models deepseek/DeepSeek-V4.1-Flash-1214 \
  --judge-model qwen/Qwen4-35B-A3B-NVFP4 \
  --second-judge-model google/Gemma-4-31B-IT-FP8-Dynamic \
  --max-completion-tokens 131072 --reasoning-effort max --temperature 1.0 --top-p 0.95 \
  --concurrency 100 --out-dir ./runs/hle_diamond/full1000

# 2. BioMysteryBench v11（全量 90/90，官方未修改 Inspect 框架）
OPENAI_BASE_URL=http://<OPENAI_COMPATIBLE_ENDPOINT>/v1 \
OPENAI_API_KEY=$(cat $OPENAI_API_KEY_FILE) \
./envs/biomysterybench/bin/inspect eval \
  ./repos/biomysterybench-inspect/task.py \
  --model openai-api/custom/deepseek/DeepSeek-V4.1-Flash-1214 \
  --model-role grader=openai-api/custom/qwen/Qwen4-35B-A3B-NVFP4 \
  -T dataset=Anthropic/BioMysteryBench-full -T image_prefix=localhost/biomystery-full \
  --message-limit 150 --reasoning-effort max --temperature 1.0 --top-p 0.95 \
  --epochs 1 --max-connections 30 --max-sandboxes 12

# 3. ARC-AGI-3（公開 25 款遊戲，官方 RHAE 計分板）
./envs/arc_agi_3/bin/python -u \
  ./scripts/run_arc_agi_3.py \
  --model deepseek/DeepSeek-V4.1-Flash-1214 \
  --max-actions 150 --reasoning-effort medium --max-tokens 32768 --timeout 1800 \
  --concurrency 10 --out-dir ./runs/arc_agi_3/rerun

# 4. FrontierMath Erdős（Epoch AI LeanOpenProblems 官方未修改 Inspect 任務）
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

## 6. 產出檔案與原始歷程索引

- **結構化結果表（CSV）：** [results.csv](./results.csv)
- **三語評測報告：** [summary.md (English)](./summary.md) · [summary_zh-CN.md (简体中文)](./summary_zh-CN.md) · [summary_zh-TW.md (繁體中文・臺灣)](./summary_zh-TW.md)
- **設定／版本／環境清單：** [configs.json](./configs.json) · [commit_shas.json](./commit_shas.json)
- **原始模型輸出、評審紀錄與完整歷程：**
  - **HLE-Diamond (Aggregated Breakdown, anti-contamination safe):** [data/hle_diamond_breakdown.json](./data/hle_diamond_breakdown.json)
  - **BioMysteryBench (Aggregated Breakdown, anti-contamination safe):** [data/biomysterybench_breakdown.json](./data/biomysterybench_breakdown.json)
  - **ARC-AGI-3 (Per-Game Public Scorecard CSV):** [data/arc_agi_3_per_game.csv](./data/arc_agi_3_per_game.csv)
  - **FrontierMath Erdős (Per-Problem Public Log CSV):** [data/frontiermath_erdos_per_problem.csv](./data/frontiermath_erdos_per_problem.csv)
- **評測腳本：** [run_hle_diamond.py](./scripts/run_hle_diamond.py)、[run_arc_agi_3.py](./scripts/run_arc_agi_3.py)、[build_bmb_full_images.py](./scripts/build_bmb_full_images.py)
