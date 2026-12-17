# `DeepSeek-V4.1-Flash-1214` 前沿基准独立评测报告

**语言版本：** [English](./summary.md) | **简体中文** | [繁體中文（臺灣）](./summary_zh-TW.md)

**评测日期（UTC）：** 2026-12-14 至 2026-12-17  
**被测模型：** `deepseek-ai/DeepSeek-V4.1-Flash-1214`（`max_model_len=262,144`）  
**独立评委模型：** `qwen/Qwen4-35B-A3B-NVFP4`（主评委）与 `google/Gemma-4-31B-IT-FP8-Dynamic`（HLE-Diamond 双评委交叉复核）

---

## 核心成绩对比总表

> **说明：** 下表中的 `DeepSeek-V4.1-Flash-1214` 成绩均为本次独立实测的一手结果；前沿闭源及前代模型参考分均来自对应同一基准版本的公开榜单或论文（任何协议差异均已明确标注）。

| Benchmark | 版本 | DeepSeek-V4.1-Flash-1214 | 顶尖前沿模型 | 前沿参考分 | 差距（Gap） | 全量 / 子集 | 协议说明 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. MysteryMechanism** | Vals AI（222 个封闭机制） | *不可公开复现* | GPT-6.3 Astra (Max) | `60.81% ± 3.28%` *(Fable 5.2 `~51.8%`)* | — | 不可用 | 私有交互环境与探针未开源（HF 仓库 `vals-ai/mysterymechanism` 仅含 `eval.yaml` 与 2 行占位 `tasks.csv`）。前代 `DeepSeek-V4.1-Flash` 公开榜为 `21.17% ± 2.75%`。 |
| **2. ARC-AGI-3** | 官方公开 25 局游戏（`arc-agi 0.9.10` / `arcengine 0.9.3`） | **`3.20%` RHAE** *(全量干净 `25/25`，`0 api_error`；`24/183` 关，`0/25` 通关；`18/25` 过 L1+，`5/25` 过 L2+，`1/25` 过 L3+ [`vc33` `18.18%`])* | Claude Fable 5.2 (XHigh, Standard Harness) | `81.2%` *(Standard；GPT-6.2 `70.3%`，Gemini 4 Carbon `65.1%`；厂商专属 Adapter `98–100%`)* | **`-78.0 pp`** *(对比 Standard)* | **公开全量（`25/25`）** | 零先验多模态视觉网格 Agent，每局 `150` 步，`reasoning_effort=medium`，`max_tokens=32768`。Pass 1 的 `15/25` 局 `300s` 超时已全部以 `timeout_s=1800s` 干净复测补齐（`0 api_error`），规范全量均值由 Pass 1 的 `2.61%` 升至 **`3.20%`**（`+0.59 pp`；两轮取优敏感性 `3.74%`；两轮合计 `19/25` 局过 L1+）。前代 `DeepSeek-V4.1-Flash` Standard 公开榜为 `0.85%`。 |
| **3. HLE-Diamond** | `cais/hle-diamond`（1,000 题；版本 `04eeb7ef`） | **`32.60% ± 2.91%`**（`326/1000`）<br>• Reasoning：**`45.40%`**（纯文 **`51.30%`** / 含图 `32.03%`）<br>• Knowledge：**`19.80%`**（纯文 `21.26%` / 含图 `15.13%`） | Claude Fable 5.2 (Max) | `~74.2%–80.2%` *(GPT-6.2/6.3 Astra `~66.9–74.6%`，Gemini 4 Neon `~69.1–71.3%`)* | **`-41.6 ~ -47.6 pp`** | **全量（`1,000/1,000`）** | 逐字沿用 `centerforaisafety/hle` 官方系统提示词、多模态图片格式与评委 rubric；`reasoning_effort=max`，`temp=1.0`，`top_p=0.95`，`max_completion_tokens=131072`。双独立评委验证：Qwen4-35B `32.60%` vs Gemma-4-31B `32.50%`（**`98.9%`** 一致率）。前代 `DeepSeek-V4-Pro` 公开参考约 `~13–16%`。 |
| **4. CritPt v2** | CritPt-Benchmark v2（70 题研究级物理） | *不可公开独立打分* | Claude Fable 5.2 (Max) | `86.3%` *(GPT-6.3 Astra `84.0%`，GPT-6.1 Sol `82.0%`，Gemini 4 Argon `72.9%`)* | — | 不可用 | 题面公开，但标准答案与代码验证测试套件位于 Artificial Analysis 需 API Key 鉴权的私有评测接口之后。前代 `deepseek-v4-1-flash-1017` 公开榜为 `50.0%`。 |
| **5. FrontierMath Erdős** | Epoch AI `LeanOpenProblems`（`apn_erdos`，`bloom_selection` 68 道开放题；commit `6d71225f`） | **`0.0%`**（`0/68`；`15/68` 改 `Spec.lean`、`10/68` 调用 `submit_proof` 均未过验真） | GPT-6.2 Astra | `10.3%`（`7/68`）*(Gemini 4 Neon `7.4%`；GPT-6.1 Sol `4.4%`；Claude Fable 5 / Opus 5 / Kimi K3 `0%`)* | **`-10.3 pp`** | **全量（`68/68`）** | 官方未修改 Inspect AI 套件 + Lean FRO `Comparator` + Landlock ABI v8（仅传 `-M strict_tools=false`）。**协议差异：** 本次为每题 `30 min` 有效算力预算且 `literature=false`（总计 `39.4` 有效小时），Epoch 官方为 `$300 / 72h` 且 `literature=true`。 |
| **6. FrontierCode 1.1 / 2.0** | Cognition v1.1（100 主集）/ v2.0（132 题） | *不可公开复现* | v1.1: Claude Opus 5.5<br>v2.0: Claude Fable 5.2 | v1.1: `54.6%`<br>v2.0: `50.2%` *(GPT-6.3 `48.4%`，Gemini 4 Neon `46.2%`)* | — | 不可用 | 真实代码仓库、私有任务描述与开源维护者合并 rubric 未对外开放。 |
| **7. BioMysteryBench** | Anthropic v11（`task 2-B`，`Anthropic/BioMysteryBench-full` 90 题；版本 `b5a889c4`） | **全量 `54.44% ± 5.25%`**（`49/90`）<br>• 人类可解：**`63.01%`**（`46/73`）<br>• 人类未解：**`17.65%`**（`3/17`）<br>• Preview 5×5：**`64.0%`**（`16/25`） | Claude Opus 5 / 5.5（可解）<br>Claude Mythos Preview（未解） | `~89.3%–90.1%`（可解）<br>`~30%`（未解）<br>*(Gemini `~87–89%` 可解)* | **`-26.3 ~ -27.1 pp`**（可解）<br>**`-12.4 pp`**（未解） | **全量（`90/90`）** + Preview（`5×5`） | 官方未修改 `safer-ai/biomysterybench-inspect`（`4c7952de`），本地构建全部 90 个独立 Docker 容器，`message_limit=150`，`tool_timeout=600s`，独立评委 `Qwen4-35B`，`0` 作弊标记，`0` 未评分样本。 |

---

## 1. 执行结论

**核心判断：** **`DeepSeek-V4.1-Flash-1214` 目前尚不足以在广义高难度底层推理、专家参数知识、视觉空间世界模型或前沿数学原创证明上与顶尖闭源模型（`Claude Fable 5.2`、`GPT-6.2/6.3 Astra`、`Gemini 4 Neon`）抗衡；它最突出的能力跃升高度集中在“工具支撑的 Agent 执行、代码/科研数据管道分析，以及纯文本符号/数理推理”这几个维度。**

本次共独立完成 **1,183 道全量公开基准任务**（1,000 道 HLE-Diamond + 90 道全量与 25 轮 Preview BioMysteryBench + 25 局全量干净 ARC-AGI-3 + 68 道全量 FrontierMath Erdős `bloom_selection`，总计消耗超过 6.9 亿 tokens），清晰刻画出该模型**高度不对称的能力画像**：

1. **真正亮眼的强项——Agent 科研管道执行与纯文本数理推理：**
   - **BioMysteryBench 全量（90/90）**：总分 **`54.44%`**，在人类专家可解的真实生信“盲盒数据”任务中达到 **`63.01%`（`46/73`）**，并在人类专家未能解出的任务中独立攻克 **`17.65%`（`3/17`：`hb010`、`hb021`、`hb045`，另在 Preview 中两度解出 `hb035`）**。尤为突出的是，它在人类可解子集上展现出 **`100%` 的提交精确率（`45/45` 全部答对、`0` 次误提交、`0/90` 作弊标记）**；几乎全部失分（`38/41 = 92.7%`）都源于过度保守的交叉验证耗尽了 `150` 轮消息上限，而非幻觉编造结论。
   - **HLE-Diamond 纯文本 Reasoning（`n=347`）**：得分高达 **`51.30%`**（数学 246 题 **`49.19%`**、CS/AI **`42.11%`**、物理 **`40.98%`**），相比早期 `DeepSeek-V4-Pro`（总分约 `~13–16%`）实现了跨代飞跃。
2. **仍存在 25–75 个百分点代差的短板：**
   - **专家参数知识与置信度校准（HLE-Diamond Knowledge `19.80%`，`n=500`）**：较自身 Reasoning 分区（`45.40%`）出现 **2.29 倍断崖式下跌**，且伴随严重的过度自信（总 RMS 校准误差 **`47.94%`**，Knowledge 分区 `55.17%`，人文社科高达 `65.08%`；所有错题中有 `39.2%` 声称置信度 $\ge 90\%$）。
   - **多模态视觉与零先验交互世界模型（HLE-Diamond 含图 `24.63%`；ARC-AGI-3 `3.20%` 全量干净 RHAE）**：引入图像后，HLE-Diamond Reasoning 准确率直降 **`-19.27 pp`**（`51.30% → 32.03%`）。在 **ARC-AGI-3** 全量 25/25 零 API 报错复测中，共有 **`18/25` 局过第 1 关**（两轮合计 `19/25`、`5/25` 过 L2+、`vc33` 达 L3/7 `18.18%`）——较前代 `DeepSeek-V4.1-Flash`（`0.85%` Standard）提升约 3.8 倍——但全场 `0/25` 通关，平均 RHAE 仅 **`3.20%`**（闭源 Standard Harness 为 `65–81%`），核心瓶颈在于视觉空间建模缓慢以及动辄撞上 `32k` token 上限的冗长思维空转（累计 `556` 次截断）。
   - **前沿开放数学原创证明（FrontierMath Erdős 全量 `0/68`）**：在 Lean 4 + Linux 沙箱跑完全部 68 题（`39.4` 有效小时）中，该模型是极其能干的计算数学/工程执行者（累计 `2,448` 次工具调用，熟练编译 `-O3` C 筛法、调用 OR-Tools CP-SAT / SCIP / SymPy、查阅 Mathlib 与 LeanPool），虽然有 `15/68` 题尝试编辑 `Spec.lean`、`10/68` 题调用 `submit_proof`，但全部因残留 `sorryAx` 被 Lean FRO `Comparator` 驳回，无一例完整证明。

---

## 2. 分项基准评测结果

### 2.1 HLE-Diamond（`cais/hle-diamond`，全量 `1,000 / 1,000`）
- **方法与置信度：** **高。** 完整评测官方 1,000 题（HF 版本 `04eeb7efa7e3e4f83a00cbd5ce436a38fd5dda23`），逐字复用 `centerforaisafety/hle`（`22ed3074`）的 `SYSTEM_PROMPT`、多模态 base64 PNG 输入、`JUDGE_PROMPT`、`calib_err` 与 Wald 95% 置信区间。推理配置：`reasoning_effort=max`，`temperature=1.0`，`top_p=0.95`，`max_completion_tokens=131072`（在 Pilot 30 捕获 `65,536` 上限导致 `26.7%` 思维链截断后调高）。由 `Qwen4-35B-A3B-NVFP4` 与 `Gemma-4-31B-IT-FP8-Dynamic` 双独立评委打分。
- **核心分数：**
  - **主评委（`Qwen4-35B`）：`326 / 1,000 = 32.60% ± 2.91%`**（RMS 校准误差 `47.94%`）
  - **第二评委（`Gemma-4-31B`）：`325 / 1,000 = 32.50% ± 2.90%`**（Reasoning `45.00%`，Knowledge `20.00%`）
  - **双评委一致率：`989 / 1,000 = 98.90%`**（仅 6 题 Qwen 判对、5 题 Gemma 判对）——证明评分几乎无评委偏差。
- **分区 × 模态 2×2 矩阵（`Qwen4-35B`）：**

| 分区 | 纯文本（Text-Only） | 多模态含图（Image） | 合计 | 视觉落差 |
| :--- | :--- | :--- | :--- | :--- |
| **Reasoning（`n=500`）** | **`51.30%`**（`178/347`） | **`32.03%`**（`49/153`） | **`45.40% ± 4.36%`**（`227/500`） | **`-19.27 pp`** |
| **Knowledge（`n=500`）** | **`21.26%`**（`81/381`） | **`15.13%`**（`18/119`） | **`19.80% ± 3.49%`**（`99/500`） | **`-6.13 pp`** |
| **总计（`n=1,000`）** | **`35.58%`**（`259/728`） | **`24.63%`**（`67/272`） | **`32.60% ± 2.91%`**（`326/1000`） | **`-10.95 pp`** |

- **按学科领域：** 棋类/逻辑/谜题 `54.55%`（`6/11`）、数学 **`49.19%`**（`121/246`）、计算机/AI **`42.11%`**（`32/76`）、物理 **`40.98%`**（`25/61`）、化学 `33.77%`（`26/77`）、生物/医学 `31.15%`（`38/122`）、工程 `29.27%`（`12/41`）、人文社科 **`19.63%`**（`32/163`）、其他 **`16.75%`**（`34/203`）。
- **按题型：** 选择题 `multipleChoice` `34.80%`（`71/204`）vs 精确填空 `exactMatch` `32.04%`（`255/796`）。
- **Token 消耗：** 输入 `409,134` tokens；输出 `36,383,119` tokens（单题均值 `36,383`；答对均值 `35,742`，答错正常结束均值 `32,296`，截断题 `131,072`）。
- **Pilot 30 诊断（`max_completion_tokens=65536`）：** 得分 `2/30 = 6.67% ± 8.93%`（双评委一致率 `100%`），及时暴露 `8/30 (26.7%)` 样本在 65k 处思考中断。将上限提至 `131,072` 后，全量 1,000 题截断率下降 9 倍至 `3.0%`（`30/1000`）。

### 2.2 BioMysteryBench v11（`Anthropic/BioMysteryBench-full` 90/90 与 `preview` 5×5=25）
- **方法与置信度：** **高。** 未修改官方 Inspect AI 评测套件（`safer-ai/biomysterybench-inspect` commit `4c7952de`，任务 `2-B`），本地逐一构建全部 90 个独立任务容器（`localhost/biomystery-full:<id>`），`reasoning_effort=max`，`temp=1.0`，`top_p=0.95`，`message_limit=150`，`tool_timeout=600s`，独立防作弊与全轨迹评委 `qwen/Qwen4-35B-A3B-NVFP4`。
- **Full 90 / 90 成绩（`epochs=1`，分三批互不重叠跑完：分 3 批互不重叠完跑；`0` 未评分，2.43 亿 tokens 中仅 `1` 次 HTTP 重试）：**
  - **总分：`49 / 90 = 54.44%（SE ± 5.25%）`**
  - **`human_solvable=yes`（人类可解，`n=73`）：`46 / 73 = 63.01%（SE ± 5.65%）`**（提交答案精确率 **`45/45 = 100%`**，零误提交；另有 1 题 `rechlnhmn1jsmsser` 在第 150 轮对话中明确给出了正确结论而被官方评委判为 `C`）
  - **`human_solvable=no`（人类专家未解，`n=17`）：`3 / 17 = 17.65%（SE ± 9.25%）`**（成功解出：`hb010`、`hb021`、`hb045`；错误提交：`hb030`、`hb047`、`hb052`；触及消息上限未提交：`11`）
  - **反作弊审计：** **`0 / 90` 例作弊**——全部轨迹均开展真实生物信息学分析（累计 `4,994` 次 `bash` 调用、`29` 次 `python`、`51` 次 `submit`；平均每题 `112.3` 条消息；消耗 `945 万` 新输入 + `2.288 亿` 缓存命中输入 + `473 万` 输出 [`349 万` 推理 tokens]）。
- **Preview 5×5（`n=25` 轮，`epochs=5`，`4,550 万` tokens，`0` 重试）：**
  - **总分：`16 / 25 = 64.00%（SE ± 9.60%）`**
  - **`human_solvable=yes`（3×5）：`14 / 15 = 93.33%`**（`hb002` `5/5`、`hb020` `5/5`、`recqgsfxqqodhjens` `4/5`）
  - **`human_solvable=no`（2×5）：`2 / 10 = 20.00%`**（`hb035` `2/5`——两度独立推导出 `hsa-let-7d-5p`；`hb024` `0/5`）。
  - 这一现象高度印证了 Anthropic 报告中的“高难任务稳定性缺口”（`hb035` 在 Preview 跑出 `2/5`，但在 Full 1-epoch 时缩小至 `let-7d-5p / let-7f-5p` 却在第 150 轮耗尽轮数）。

### 2.3 ARC-AGI-3（全部 25 个官方公开交互环境 — 全量 25/25 干净终版）
- **方法与置信度：** **高。** 使用官方 `arc-agi==0.9.10` 与 `arcengine==0.9.3` RHAE 计分板完成全部 25 个公开游戏且全程 **`0 api_error`**；零先验多模态视觉网格 Agent（`64×64` 网格 8 倍最近邻放大至 `512×512` PNG，每局 `150` 步，`reasoning_effort=medium`，`max_tokens=32768`）。需注意与 ARC Prize 半私有测试集及各厂商专属状态压缩 Adapter 存在协议差异。
- **全量 25/25 干净规范结果（`10` 局 Pass 1 零报错 + `15` 局 Pass 2 `timeout_s=1800s` 干净复测，总计 `0 api_error`）：**
  - **官方平均 RHAE：** **`3.20%`**（Pass 1 含 15 局 `300s` 超时原值：`2.61%`，净增 **`+0.59 pp`**；两轮取优敏感性参考：`3.74%`）
  - **通关进度：** 共完成 **`24 / 183（13.11%）`** 个关卡，累计 `3,695` 步操作（`0 / 25` 局通关；**`18/25`（`72%`）** 过 L1+ [两轮合计 `19/25 = 76%`]；**`5/25`** 过 L2+ [`vc33` **L3/7 `18.18%`**、`ar25` L2/8 `8.33%`、`s5i5` L2/8 `8.32%`、`tu93` L2/9 `4.82%`、`su15` L2/9 `2.79%`]）
  - **Pass 2 全部 15 局干净复测均值：** `4.27%`（`18/109` 关）；显著抬升项包括 `vc33` `1.75% → 18.18%`（L3/7）、`s5i5` `2.52% → 8.32%`（L2/8）、`cd82` `0.00% → 2.25%`（L1/6）、`g50t` `0.00% → 1.76%`（L1/7）、`bp35` `0.00% → 0.51%`（L1/9）、`sp80` `3.74% → 4.76%`、`su15` `2.22% → 2.79%`（L2/9）；采样波动回落项为 `ar25` `16.67% → 8.33%`、`m0r0` `4.76% → 0.00%`。
  - **Token 消耗与诊断：** `778 万` 输入 tokens，`5,658 万` 输出 tokens（含 `5,532 万` 推理 tokens，占比 `97.8%`）；`556` 次 `32k` 截断、`370` 步无变化操作（`10.0%`）、`2` 次 JSON 错、**`0` 次 API 错**。
  - **结论核验：** 全部 15 局超时补齐后成绩仅从 `2.61%` 升至 **`3.20%`**——虽达前代 `DeepSeek-V4.1-Flash`（`0.85%` Standard）的 ~3.8 倍，但仍落后闭源 Standard Harness（`65–81%`）**`-78.0 pp`**，彻底证实瓶颈是视觉空间世界模型与 32k 思考空转，而非框架超时。

### 2.4 FrontierMath Erdős（`LeanOpenProblems`，全量 `68 / 68` `bloom_selection`）
- **方法与置信度：** **高（在 30 分钟闭卷协议下）。** 严格采用未修改的官方 `epoch-research/LeanOpenProblems`（commit `6d71225f`、`formal-conjectures` `f5f23b44304b`）及 Landlock ABI v8 下的官方 Lean FRO `Comparator`（`agent_type=deep`，`-M strict_tools=false`）。本次跑完**全部 `68 / 68`（`100%`）** `bloom_selection` 开放题，每题 `30 min` 有效运行时间且 `literature=false`（累计 `39.4` 有效小时；官方协议为 `$300 / 72h` 且 `literature=true`）。
- **全量 68 道独立开放题成绩**（`pilot5`, `batch2`, `batch3_clean`–`batch12_clean`；后 48 题补跑 0 报错）：
  - **得分：** **`0 / 68 = 0.0%`**
  - **形式化证明产出：** **`15 / 68`** 题编辑过 `Spec.lean`，**`10 / 68`** 题调用过 `submit_proof`（`Erdos89, 172, 213, 371, 406, 508, 672, 714, 1057, 1159`），全部因 `Illegal axiom detected: 'sorryAx'` 被 Lean FRO `Comparator` 驳回
  - **沙箱工具调用：** 共 **`2,448`** 次工具调用（`2,139` 次 `bash`、`309` 次其他工具），C/Python/SAT/MILP/SymPy/Lean 执行流畅
  - **Token 消耗：** `1,049 万` 新输入 + `2.859 亿` 缓存命中输入 + `1,042 万` 输出（`967 万` 推理 tokens），总计 **`3.068 亿`** tokens。
- **协议差异说明：** 即使在 Epoch 官方 `$300/72h` 满额预算下，`Claude Fable 5`、`Claude Opus 5`、`Kimi K3` 与 `Grok 4.7` 同样为 `0/68`，仅有 `GPT-6.2 Astra`（`7/68 = 10.3%`）、`Gemini 4 Neon`（`5/68 = 7.4%`）与 `GPT-6.1 Sol`（`3/68 = 4.4%`）破零。全量 68 题（`39.4` 有效小时）中模型多次尝试修改 `Spec.lean`（`15/68`）与提交（`10/68`），但始终未能消除 `sorryAx` 产出完整形式化证明。

### 2.5 不可公开复现的 3 项基准（已核验）
- **MysteryMechanism（Vals AI）：** HF 仓库 `vals-ai/mysterymechanism` 仅包含 `eval.yaml` 与 2 行示例 `tasks.csv`，222 个封闭机制与交互探针均未公开。
- **CritPt v2（CritPt-Benchmark / Artificial Analysis）：** 题目开放，但标准答案与验证脚本部署在需 API Key 授权的 Artificial Analysis 私有服务器上（`/api/v2/critpt/evaluate`）。
- **FrontierCode 1.1 / 2.0（Cognition）：** 私有代码仓库、任务上下文及维护者合并标准均未开源。

---

## 3. 量化失败归因分析（严格区分 MODEL 与 HARNESS / TOOL / ENV 失败）

将四个已跑通基准的失败原因严格划分为**模型自身失败（MODEL FAILURE）**与**框架/工具/环境失败（HARNESS / TOOL / ENV FAILURE）**后可见：**超过 96% 的失分属于真实的模型能力局限**，而所有工程/环境异常均已被隔离、定位并量化了影响边界：

| 基准 | 未通过总数 | 模型失败（MODEL FAILURE，量化） | 框架 / 工具 / 环境失败（HARNESS / TOOL / ENV FAILURE，量化及影响） |
| :--- | :--- | :--- | :--- |
| **HLE-Diamond（`1,000`）** | `674 / 1,000`（`67.4%`） | • **专家知识缺失/错误（`knowledge` 正常结束错答）：** `394 / 674`（`58.5%`）<br>• **多步或视觉推理错误（`reasoning` 正常结束错答）：** `250 / 674`（`37.1%`），其中含图推理失分 `104` 题（含图错误率高达 `68%`）<br>• **131k 思考上限截断（`length`）：** `30 / 674`（`4.5%`）——`28` 例为连贯的过度思考（`23` 推理、`7` 知识），`2` 例为重复退化死循环<br>• **严重过度自信/校准失衡：** `264 / 674`（`39.2%`）道错题声称置信度 $\ge 90\%$（RMS 校准误差 `47.94%`）<br>• **格式轻微漂移（缺失 `Answer:` 标题）：** `14 / 970`（`1.4%`，评委仍准确抽取判定） | • **API 传输报错：** `1 / 1,000`（`67c32ff291ad7874b8ccd4f2`），已通过 `--retry-api-errors` 完整恢复（剩余 `0`）<br>• **主评委 JSON 解析异常：** `1 / 1,000`（`67418f4d1cf0c9eba73432cc`），第二评委 `Gemma-4-31B` 经 `json_schema` 确认判为 `no`，`0` 分数误差<br>• **Pilot 阶段 `65k` 上限截断：** Pilot 中 `8/30 (26.7%)` 截断，全量提至 `131,072` 后已解决 |
| **BioMysteryBench 全量（`90`）** | `41 / 90`（`45.6%`） | • **长程节奏失控 / 过度验证触及 `message_limit=150` 未提交：** **`38 / 41`（`92.7%`）**——其中 `25` 题探索未完（`16` 可解、`9` 未解），`12` 题已高度逼近正确答案却未及时 `submit()`（`10` 可解、`2` 未解，如 `hb031` 已锁定诺如病毒 GII、`hb035` 已收窄至 `let-7d-5p/let-7f-5p`），`1` 题轨迹聚类有误（`hb016`）<br>• **提交了错误答案：** **`3 / 41`（`7.3%`）**——全部出现在 `human_solvable=no`（`hb030`、`hb047`、`hb052`）；**`human_solvable=yes` 提交零误判！**<br>• **作弊 / 泄题：** `0 / 90` | • **2.43 亿 tokens 中 HTTP 重试：** 仅 `1` 次瞬时重试（已恢复）<br>• **容器崩溃 / 未评分：** `0 / 90`<br>• **Rootless Podman netns 清理告警：** 评分结束后的非致命网络命名空间回收告警（涉及约 13 个已退出容器，对得分 `0` 影响，已清理） |
| **ARC-AGI-3（`25` 公开游戏）** | `25 / 25` 未通关（全量干净 `159/183` 关未破） | • **单步撞上 32k 思考上限（`length_truncation` → `invalid_action`）：** 全量干净 25 局共发生 **`556`** 次（Pass 2 单局高达 `11–64` 次——*复杂视觉状态下的头号杀手！*）<br>• **视觉空间世界模型与跨关卡规划薄弱：** 能在 `18/25 (72%)` 游戏过第 1 关、`vc33` 打到 L3/7（`18.18%`），但仍无一通关（`24/183` 关，`0/25` 通关）<br>• **无效操作（`no_change_steps`）：** `370 / 3,695`（`10.0%`）<br>• **工具 JSON 格式错误（`tool_json_error`）：** 全量 `3,695` 步中仅 `2` 次 | • **Pass 1 `timeout_s=300s` 超时中止（`api_error`）：** 曾导致 `15/25` 局提前停止。Pass 2 已将全部 `15/15` 局以 `timeout_s=1800s` 补完（**全量 `0 api_error`**），规范均值仅从 `2.61%` 升至 **`3.20%`（`+0.59 pp`；两轮取优 `3.74%`）**，彻底排除超时干扰。 |
| **FrontierMath Erdős（全量 `68` 题）** | `68 / 68`（`100%`） | • **数值搜索执念 / 证明构造未闭环（`68/68`）：** 多数预算仍耗费在 Python/C/SAT/CAS 小规模数值反例穷举；`15/68` 题编辑了 `Spec.lean`、`10/68` 题调用 `submit_proof`，但全部因残留 `sorryAx` 未通过验真。<br>• **沙箱与工具执行：** 表现极佳（`2,139` 次 bash，累计 `2,448` 次工具调用，`39.4` 有效小时）——失败源自数学证明深度不足，而非编码或工具故障。 | • **OpenAI 兼容接口拒绝 `strict_tools=True`（仅烟雾测试）：** 通过 Inspect 原生参数 `-M strict_tools=false` 干净解决（`0` 行代码改动）<br>• **预算耗尽后的 Podman SQLite 锁（早期 `9/68` 题）：** 发生于用完 `1800s` 预算且 `0` 修改 `Spec.lean` 后的容器回收阶段。其余全部 `59/68` 题（含后 48 题补跑 0 报错）均 100% 干净通过 Lean FRO `Comparator` 校验（`sorryAx`）。 |

---

## 4. Agent 执行能力 vs. 底层推理能力分析

> **核心研究问题：** *「DeepSeek 1214 是否真的在底层高难度推理上具备与闭源前沿模型竞争的实力，还是它的主要提升集中在 Agent 执行、编码和计算机操作环境？」*

跨五个认知维度的实测证据给出了**清晰且可量化的答案**：**`DeepSeek-V4.1-Flash-1214` 的主要进步明显集中在“工具增强的 Agent 执行”与“纯文本符号推理”上，尚未转化为广义前沿底层推理、交互式世界模型习得或原创科研证明的竞争力。**

1. **Agent 执行与工具编排（最强轴——逼近中上前沿梯队）：**
   - 在 BioMysteryBench 累计 `4,994` 次 bash 与 LeanOpenProblems `2,139` 次 bash 中，模型稳定处理杂乱的真实生物数据格式（`mzML`、`FASTQ`、`VCF`、`TPM`、`ATAC-seq`、`miRTarBase`），自主下载参考基因组/人群频率库、编写 Python/R/C 分析脚本、调度 SAT/MILP/CAS 求解器，并在 73 道人类可解生信题中做到 **`0` 次错判提交**。其主要工程短板反而是“过度求稳”（`38/41` 失分是因未及时调用 `submit()` 而撞上 150 轮上限）。
2. **科学研究推理（强工具依赖——有真实数据时强、闭卷推理弱）：**
   - 在配备 Linux 沙箱与原始实验数据的 **BioMysteryBench** 中，它拿到人类可解 **`63.01%`**，并能解出 **`3/17 (17.65%)`** 人类专家未解难题（约达 Claude Mythos Preview `~30%` 的六成）。
   - 一旦剥离工具进入闭卷 **HLE-Diamond**，其生物/医学（`31.15%`）、化学（`33.77%`）与工程（`29.27%`）即落后闭源前沿 35–45 个百分点。
3. **专家参数知识 vs. 符号推理（鲜明的 2.29 倍剪刀差）：**
   - **HLE-Diamond 纯文本 Reasoning 达 `51.30%`**（数学 `49.19%`、CS/AI `42.11%`、物理 `40.98%`），印证了强 RL 训练对纯文本符号演绎的显著拉升。
   - 但 **Knowledge 仅 `19.80%`**（人文社科 `19.63%`、其他 `16.75%`）伴随 `55.17%` 校准误差，暴露了 Flash 级 MoE 在长尾专家记忆容量和不确定性自知上的固有天花板。
4. **交互式世界模型习得与多模态空间推理（最弱轴——落后 60–75 个百分点）：**
   - **HLE-Diamond 含图推理大跌 `-19.27 pp`** 与 **ARC-AGI-3 全量干净仅 `3.20%` RHAE（`0/25` 通关）**指向同一根本瓶颈：当任务缺乏文本先验与代码执行反馈、必须纯粹通过视觉状态变化归纳潜在规则时，模型会陷入 `32,768` token 的语言化过度思考死循环（25 局累计 `556` 次截断），而非高效的空间假设检验。
5. **研究级数学定理发现（FrontierMath Erdős 全量 `0/68`）：**
   - 极强的沙箱编码能力无法替代原创数学洞察。历经 `39.4` 有效小时与 `2,448` 次工具调用（`15/68` 题尝试编辑 `Spec.lean`、`10/68` 题发起提交），仍未能消除 `sorryAx` 产出任何一道完整形式化证明。

**总结判断：** `DeepSeek-V4.1-Flash-1214` 是一款**性价比与吞吐极佳的开源 Agent 执行器、生信/数据分析与编程主力模型**，同时具备不错的**纯文本 STEM 符号推理底座（HLE-Diamond 纯文推理 `51.3%`）**；但在开放式前沿底层推理、多模态世界模型、广博专家知识与原创研究数学上，与 `Claude Fable 5.2`、`GPT-6.2/6.3 Astra` 和 `Gemini 4 Neon` 仍存在 **25–75 个百分点**的清晰代差。

---

## 5. 可复现性说明

所有官方评测仓库均保持 **100% 原始无改动（`git status` 全净）**，完整记录了 commit SHA、HF 数据集版本钉选、Python 虚拟环境依赖快照及推理服务配置：

- **权重与引擎：** `deepseek-ai/DeepSeek-V4.1-Flash-1214`（`max_model_len=262144`）
- **模型 ID：** `deepseek/DeepSeek-V4.1-Flash-1214`
- **独立评委：** `qwen/Qwen4-35B-A3B-NVFP4`、`google/Gemma-4-31B-IT-FP8-Dynamic`
- **完整配置与环境归档：** [configs.json](./configs.json) · [commit_shas.json](./commit_shas.json)

```bash
# 1. HLE-Diamond（全量 1,000 题，双评委复核）
HF_HUB_CACHE=./hf_cache/hub \
HF_DATASETS_CACHE=./hf_cache/datasets \
./envs/hle_diamond/bin/python \
  ./scripts/run_hle_diamond.py \
  --models deepseek/DeepSeek-V4.1-Flash-1214 \
  --judge-model qwen/Qwen4-35B-A3B-NVFP4 \
  --second-judge-model google/Gemma-4-31B-IT-FP8-Dynamic \
  --max-completion-tokens 131072 --reasoning-effort max --temperature 1.0 --top-p 0.95 \
  --concurrency 100 --out-dir ./runs/hle_diamond/full1000

# 2. BioMysteryBench v11（全量 90/90，官方未修改 Inspect 套件）
OPENAI_BASE_URL=http://<OPENAI_COMPATIBLE_ENDPOINT>/v1 \
OPENAI_API_KEY=$(cat $OPENAI_API_KEY_FILE) \
./envs/biomysterybench/bin/inspect eval \
  ./repos/biomysterybench-inspect/task.py \
  --model openai-api/custom/deepseek/DeepSeek-V4.1-Flash-1214 \
  --model-role grader=openai-api/custom/qwen/Qwen4-35B-A3B-NVFP4 \
  -T dataset=Anthropic/BioMysteryBench-full -T image_prefix=localhost/biomystery-full \
  --message-limit 150 --reasoning-effort max --temperature 1.0 --top-p 0.95 \
  --epochs 1 --max-connections 30 --max-sandboxes 12

# 3. ARC-AGI-3（公开 25 局游戏，官方 RHAE 计分板）
./envs/arc_agi_3/bin/python -u \
  ./scripts/run_arc_agi_3.py \
  --model deepseek/DeepSeek-V4.1-Flash-1214 \
  --max-actions 150 --reasoning-effort medium --max-tokens 32768 --timeout 1800 \
  --concurrency 10 --out-dir ./runs/arc_agi_3/rerun

# 4. FrontierMath Erdős（Epoch AI LeanOpenProblems 官方未修改 Inspect 任务）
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

## 6. 交付物与原始轨迹索引

- **结构化结果表（CSV）：** [results.csv](./results.csv)
- **三语评测报告：** [summary.md (English)](./summary.md) · [summary_zh-CN.md (简体中文)](./summary_zh-CN.md) · [summary_zh-TW.md (繁體中文・臺灣)](./summary_zh-TW.md)
- **配置 / 版本 / 环境清单：** [configs.json](./configs.json) · [commit_shas.json](./commit_shas.json)
- **原始模型输出、评委日志与完整轨迹：**
  - **HLE-Diamond (Aggregated Breakdown, anti-contamination safe):** [data/hle_diamond_breakdown.json](./data/hle_diamond_breakdown.json)
  - **BioMysteryBench (Aggregated Breakdown, anti-contamination safe):** [data/biomysterybench_breakdown.json](./data/biomysterybench_breakdown.json)
  - **ARC-AGI-3 (Per-Game Public Scorecard CSV):** [data/arc_agi_3_per_game.csv](./data/arc_agi_3_per_game.csv)
  - **FrontierMath Erdős (Per-Problem Public Log CSV):** [data/frontiermath_erdos_per_problem.csv](./data/frontiermath_erdos_per_problem.csv)
- **评测脚本：** [run_hle_diamond.py](./scripts/run_hle_diamond.py)、[run_arc_agi_3.py](./scripts/run_arc_agi_3.py)、[build_bmb_full_images.py](./scripts/build_bmb_full_images.py)
