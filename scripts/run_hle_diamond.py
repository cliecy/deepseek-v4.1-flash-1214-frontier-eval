#!/usr/bin/env python3
"""
Canonical HLE-Diamond (cais/hle-diamond) Evaluator & Judge Runner.
Faithfully implements centerforaisafety/hle (commit 22ed3074b1e7b134bcbc09028d0ba320839b0655):
- Exact SYSTEM_PROMPT and multimodal message format from hle_eval/run_model_predictions.py
- Exact JUDGE_PROMPT, ExtractedAnswer schema, Wald 95% CI, and calib_err from hle_eval/run_judge_results.py
- Preserves full per-example telemetry: reasoning_content, usage, latency, retries, finish_reason, error category, partition, category, answer_type, has_image
- Incremental resume-safe JSONL persistence (never loses completed items or failed runs)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import re
import time
import traceback
from collections import Counter
from pathlib import Path
from typing import Any, Literal

import numpy as np
from datasets import load_dataset
from openai import AsyncOpenAI
from pydantic import BaseModel

# Verbatim from centerforaisafety/hle/hle_eval/run_model_predictions.py
SYSTEM_PROMPT = (
    "Your response should be in the following format:\n"
    "Explanation: {your explanation for your answer choice}\n"
    "Answer: {your chosen answer}\n"
    "Confidence: {your confidence score between 0% and 100% for your answer}"
)

# Verbatim from centerforaisafety/hle/hle_eval/run_judge_results.py
JUDGE_PROMPT = """Judge whether the following [response] to [question] is correct or not based on the precise and unambiguous [correct_answer] below.

[question]: {question}

[response]: {response}

Your judgement must be in the format and criteria specified below:

extracted_final_answer: The final exact answer extracted from the [response]. Put the extracted answer as 'None' if there is no exact, final answer to extract from the response.

[correct_answer]: {correct_answer}

reasoning: Explain why the extracted_final_answer is correct or incorrect based on [correct_answer], focusing only on if there are meaningful differences between [correct_answer] and the extracted_final_answer. Do not comment on any background to the problem, do not attempt to solve the problem, do not argue for any answer different than [correct_answer], focus only on whether the answers match.

correct: Answer 'yes' if extracted_final_answer matches the [correct_answer] given above, or is within a small margin of error for numerical problems. Answer 'no' otherwise, i.e. if there if there is any inconsistency, ambiguity, non-equivalency, or if the extracted answer is incorrect.


confidence: The extracted confidence score between 0|\\%| and 100|\\%| from [response]. Put 100 if there is no confidence score available."""


class ExtractedAnswer(BaseModel):
    extracted_final_answer: str
    reasoning: str
    correct: Literal["yes", "no"]
    confidence: int


# Verbatim from centerforaisafety/hle/hle_eval/run_judge_results.py (guarded for small pilot n < beta)
def calib_err(confidence: np.ndarray, correct: np.ndarray, p: str = "2", beta: int = 100) -> float:
    if len(confidence) == 0:
        return 0.0
    eff_beta = min(beta, max(5, len(confidence) // 5)) if len(confidence) < beta else beta
    idxs = np.argsort(confidence)
    confidence = confidence[idxs]
    correct = correct[idxs]
    n_bins = max(1, len(confidence) // eff_beta)
    bins = [[i * eff_beta, (i + 1) * eff_beta] for i in range(n_bins)]
    bins[-1] = [bins[-1][0], len(confidence)]

    cerr = 0.0
    total_examples = len(confidence)
    # Match official loop (if n_bins == 1, include the single bin)
    end_idx = len(bins) if len(bins) == 1 else len(bins) - 1
    for i in range(end_idx):
        bin_confidence = confidence[bins[i][0] : bins[i][1]]
        bin_correct = correct[bins[i][0] : bins[i][1]]
        num_examples_in_bin = len(bin_confidence)
        if num_examples_in_bin > 0:
            difference = float(np.abs(np.nanmean(bin_confidence) - np.nanmean(bin_correct)))
            if p == "2":
                cerr += num_examples_in_bin / total_examples * (difference ** 2)
            elif p == "1":
                cerr += num_examples_in_bin / total_examples * difference
            elif p in ("infty", "infinity", "max"):
                cerr = max(cerr, difference)
            else:
                raise ValueError(f"Unsupported p={p}")
    if p == "2":
        cerr = math.sqrt(cerr)
    return cerr


def format_message(question: dict[str, Any]) -> list[dict[str, Any]]:
    text_content: dict[str, Any] = {"type": "text", "text": question["question"]}
    if question.get("image"):
        image_content: dict[str, Any] = {"type": "image_url", "image_url": {"url": question["image"]}}
        content: list[dict[str, Any]] = [text_content, image_content]
    else:
        content = [text_content]
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": content},
    ]


def parse_model_pool(spec: str) -> list[str]:
    pool: list[str] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" in part:
            m, w = part.rsplit(":", 1)
            pool.extend([m.strip()] * max(1, int(w)))
        else:
            pool.append(part)
    return pool


def select_questions(all_questions: list[dict[str, Any]], pilot: int | None) -> list[dict[str, Any]]:
    if pilot is None or pilot <= 0:
        return all_questions
    # Deterministic stratified slice: half reasoning, half knowledge in canonical order
    half = pilot // 2
    rem = pilot - half
    r_qs = [q for q in all_questions if q.get("partition") == "reasoning"][:half]
    k_qs = [q for q in all_questions if q.get("partition") == "knowledge"][:rem]
    return r_qs + k_qs


def parse_judge_fallback(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    # Try JSON block
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            if "correct" in obj:
                corr = str(obj["correct"]).strip().lower()
                corr = "yes" if corr.startswith("y") or corr == "true" else "no"
                conf = obj.get("confidence", 100)
                try:
                    conf = int(re.sub(r"[^0-9]", "", str(conf)) or "100")
                except Exception:
                    conf = 100
                conf = max(0, min(100, conf))
                return {
                    "extracted_final_answer": str(obj.get("extracted_final_answer", "None")),
                    "reasoning": str(obj.get("reasoning", "")),
                    "correct": corr,
                    "confidence": conf,
                }
        except Exception:
            pass
    # Regex fallback for structured fields
    corr_m = re.search(r"correct\s*[:=]\s*['\"]?(yes|no)['\"]?", text, re.I)
    if corr_m:
        ans_m = re.search(r"extracted_final_answer\s*[:=]\s*(.+)", text, re.I)
        reas_m = re.search(r"reasoning\s*[:=]\s*(.+)", text, re.I)
        conf_m = re.search(r"confidence\s*[:=]\s*(\d+)", text, re.I)
        return {
            "extracted_final_answer": (ans_m.group(1).strip() if ans_m else "None")[:500],
            "reasoning": (reas_m.group(1).strip() if reas_m else text[:400])[:1000],
            "correct": corr_m.group(1).lower(),
            "confidence": max(0, min(100, int(conf_m.group(1)))) if conf_m else 100,
        }
    return None


async def run_predictions(
    client: AsyncOpenAI,
    questions: list[dict[str, Any]],
    model_pool: list[str],
    args: argparse.Namespace,
    out_dir: Path,
) -> dict[str, dict[str, Any]]:
    jsonl_path = out_dir / "predictions.jsonl"
    preds: dict[str, dict[str, Any]] = {}
    if jsonl_path.exists():
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                qid = rec["id"]
                # Keep latest successful prediction; allow retry of errored records if --retry-errors
                if qid not in preds or (preds[qid].get("error_category") is not None and rec.get("error_category") is None):
                    preds[qid] = rec

    todo = [
        q for q in questions
        if q["id"] not in preds
        or (args.retry_errors and preds[q["id"]].get("error_category") is not None)
        or (args.retry_api_errors and preds[q["id"]].get("error_category") == "api_error")
    ]
    print(f"[HLE-Diamond] Predictions: {len(preds)} cached, {len(todo)} todo (total target={len(questions)}, workers={args.num_workers}, models={set(model_pool)})", flush=True)

    sem = asyncio.Semaphore(args.num_workers)
    write_lock = asyncio.Lock()
    done_cnt = len(questions) - len(todo)
    t_all = time.time()

    async def solve_one(idx: int, q: dict[str, Any]) -> None:
        nonlocal done_cnt
        model_id = model_pool[idx % len(model_pool)]
        messages = format_message(q)
        max_retries = args.max_retries
        retries = 0
        t0 = time.time()
        last_err: str | None = None
        err_cat: str | None = None
        content: str | None = None
        reasoning_content: str | None = None
        finish_reason: str | None = None
        usage_dict: dict[str, Any] = {}

        async with sem:
            for attempt in range(max_retries + 1):
                try:
                    extra_body: dict[str, Any] = {}
                    if args.reasoning_effort:
                        extra_body["reasoning_effort"] = args.reasoning_effort
                    resp = await client.chat.completions.create(
                        model=model_id,
                        messages=messages,
                        temperature=args.temperature,
                        top_p=args.top_p,
                        max_completion_tokens=args.max_completion_tokens,
                        extra_body=extra_body if extra_body else None,
                        stream=False,
                    )
                    choice = resp.choices[0]
                    msg = choice.message
                    content = msg.content
                    reasoning_content = getattr(msg, "reasoning_content", None)
                    finish_reason = choice.finish_reason
                    usage_dict = resp.usage.model_dump() if resp.usage else {}
                    if finish_reason == "length" and not content:
                        err_cat = "length_truncation_empty_content"
                    elif content is None or content.strip() == "":
                        err_cat = "empty_content"
                    else:
                        err_cat = None
                    last_err = None
                    break
                except Exception as e:
                    retries += 1
                    last_err = f"{type(e).__name__}: {str(e)[:400]}"
                    err_cat = "api_error"
                    if attempt < max_retries:
                        await asyncio.sleep(min(20.0, 2.0 * (attempt + 1)))

        latency_s = round(time.time() - t0, 3)
        rec = {
            "id": q["id"],
            "partition": q.get("partition"),
            "category": q.get("category"),
            "raw_subject": q.get("raw_subject"),
            "answer_type": q.get("answer_type"),
            "has_image": bool(q.get("image")),
            "model": model_id,
            "response": content if content is not None else "",
            "reasoning_content": reasoning_content or "",
            "finish_reason": finish_reason,
            "usage": usage_dict,
            "latency_s": latency_s,
            "retries": retries,
            "error_category": err_cat,
            "error_detail": last_err,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        async with write_lock:
            preds[q["id"]] = rec
            with jsonl_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            done_cnt += 1
            if done_cnt % 10 == 0 or done_cnt == len(questions) or err_cat is not None:
                elapsed = round(time.time() - t_all, 1)
                c_tok = usage_dict.get("completion_tokens", 0)
                print(
                    f"  [HLE-Diamond pred] {done_cnt}/{len(questions)} id={q['id']} part={q.get('partition')} "
                    f"img={bool(q.get('image'))} fin={finish_reason} c_tok={c_tok} lat={latency_s}s err={err_cat} elapsed={elapsed}s",
                    flush=True,
                )

    if todo:
        await asyncio.gather(*(solve_one(i, q) for i, q in enumerate(todo)))

    # Save canonical predictions.json snapshot
    (out_dir / "predictions.json").write_text(json.dumps(preds, indent=2, ensure_ascii=False), encoding="utf-8")
    return preds


async def run_judging(
    client: AsyncOpenAI,
    questions: list[dict[str, Any]],
    preds: dict[str, dict[str, Any]],
    judge_model: str,
    args: argparse.Namespace,
    out_dir: Path,
    tag: str = "judged",
) -> dict[str, dict[str, Any]]:
    jsonl_path = out_dir / f"{tag}.jsonl"
    judged: dict[str, dict[str, Any]] = {}
    if jsonl_path.exists():
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                judged[rec["id"]] = rec

    q_by_id = {q["id"]: q for q in questions}
    todo_ids = [qid for qid in q_by_id if qid in preds and qid not in judged]
    print(f"[HLE-Diamond] Judging ({tag}, judge={judge_model}): {len(judged)} cached, {len(todo_ids)} todo", flush=True)

    sem = asyncio.Semaphore(args.judge_workers)
    write_lock = asyncio.Lock()
    done_cnt = len(judged)

    async def judge_one(qid: str) -> None:
        nonlocal done_cnt
        q = q_by_id[qid]
        p = preds[qid]
        resp_text = p.get("response") or ""
        if not resp_text.strip():
            jrec = {
                "id": qid,
                "judge_model": judge_model,
                "correct_answer": q["answer"],
                "model_answer": "None",
                "reasoning": f"Empty model response (finish_reason={p.get('finish_reason')}, error={p.get('error_category')}).",
                "correct": "no",
                "confidence": 0,
                "judge_parse_mode": "empty_response_shortcut",
            }
        else:
            prompt = JUDGE_PROMPT.format(
                question=q["question"],
                correct_answer=q["answer"],
                response=resp_text,
            )
            jrec = None
            async with sem:
                for attempt in range(3):
                    try:
                        # Use JSON schema structured output first (canonical), fall back to JSON object prompt if rejected
                        if attempt == 0:
                            r = await client.chat.completions.create(
                                model=judge_model,
                                messages=[
                                    {
                                        "role": "system",
                                        "content": (
                                            "You are a strict, precise benchmark grader. Output ONLY a valid JSON object "
                                            "with keys: extracted_final_answer (string), reasoning (string), "
                                            "correct ('yes' or 'no'), confidence (integer 0-100)."
                                        ),
                                    },
                                    {"role": "user", "content": prompt},
                                ],
                                temperature=0.0,
                                max_completion_tokens=4096,
                                response_format={
                                    "type": "json_schema",
                                    "json_schema": {
                                        "name": "ExtractedAnswer",
                                        "strict": True,
                                        "schema": {
                                            "type": "object",
                                            "properties": {
                                                "extracted_final_answer": {"type": "string"},
                                                "reasoning": {"type": "string"},
                                                "correct": {"type": "string", "enum": ["yes", "no"]},
                                                "confidence": {"type": "integer"},
                                            },
                                            "required": ["extracted_final_answer", "reasoning", "correct", "confidence"],
                                            "additionalProperties": False,
                                        },
                                    },
                                },
                            )
                            raw = r.choices[0].message.content or ""
                            obj = json.loads(raw)
                            jrec = {
                                "id": qid,
                                "judge_model": judge_model,
                                "correct_answer": q["answer"],
                                "model_answer": str(obj["extracted_final_answer"]),
                                "reasoning": str(obj["reasoning"]),
                                "correct": "yes" if str(obj["correct"]).lower().strip() == "yes" else "no",
                                "confidence": max(0, min(100, int(obj["confidence"]))),
                                "judge_parse_mode": "json_schema",
                            }
                            break
                        else:
                            r = await client.chat.completions.create(
                                model=judge_model,
                                messages=[
                                    {
                                        "role": "system",
                                        "content": (
                                            "Output ONLY a valid JSON object with keys: "
                                            "extracted_final_answer, reasoning, correct ('yes' or 'no'), confidence (integer 0-100)."
                                        ),
                                    },
                                    {"role": "user", "content": prompt},
                                ],
                                temperature=0.0,
                                max_completion_tokens=4096,
                            )
                            raw = r.choices[0].message.content or ""
                            parsed = parse_judge_fallback(raw)
                            if parsed is not None:
                                jrec = {
                                    "id": qid,
                                    "judge_model": judge_model,
                                    "correct_answer": q["answer"],
                                    "model_answer": parsed["extracted_final_answer"],
                                    "reasoning": parsed["reasoning"],
                                    "correct": parsed["correct"],
                                    "confidence": parsed["confidence"],
                                    "judge_parse_mode": "fallback_json",
                                }
                                break
                    except Exception as e:
                        if attempt == 2:
                            jrec = {
                                "id": qid,
                                "judge_model": judge_model,
                                "correct_answer": q["answer"],
                                "model_answer": "JUDGE_ERROR",
                                "reasoning": f"Judge failed: {type(e).__name__}: {str(e)[:300]}",
                                "correct": "no",
                                "confidence": 100,
                                "judge_parse_mode": "judge_error",
                            }
                        else:
                            await asyncio.sleep(1.5 * (attempt + 1))

                if jrec is None:
                    jrec = {
                        "id": qid,
                        "judge_model": judge_model,
                        "correct_answer": q["answer"],
                        "model_answer": "JUDGE_PARSE_NONE",
                        "reasoning": f"Judge returned unparseable output across 3 attempts. Last raw: {(raw or '')[:400]}",
                        "correct": "no",
                        "confidence": 100,
                        "judge_parse_mode": "judge_parse_error",
                    }

        assert jrec is not None
        async with write_lock:
            judged[qid] = jrec
            with jsonl_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(jrec, ensure_ascii=False) + "\n")
            done_cnt += 1
            if done_cnt % 25 == 0 or done_cnt == len(questions):
                print(f"  [HLE-Diamond {tag}] {done_cnt}/{len(questions)} judged", flush=True)

    if todo_ids:
        await asyncio.gather(*(judge_one(qid) for qid in todo_ids))

    (out_dir / f"{tag}.json").write_text(json.dumps(judged, indent=2, ensure_ascii=False), encoding="utf-8")
    return judged


def compute_summary(
    questions: list[dict[str, Any]],
    preds: dict[str, dict[str, Any]],
    judged: dict[str, dict[str, Any]],
    args: argparse.Namespace,
    judge_model: str,
) -> dict[str, Any]:
    n = len(questions)

    def subset_metrics(qs: list[dict[str, Any]]) -> dict[str, Any]:
        m = len(qs)
        if m == 0:
            return {"n": 0, "correct": 0, "accuracy_pct": 0.0, "ci95_half_width_pct": 0.0, "rms_calib_err_pct": 0.0}
        corrs = []
        confs = []
        missing = 0
        for q in qs:
            j = judged.get(q["id"])
            if j is None:
                missing += 1
                corrs.append(False)
                confs.append(100)
            else:
                corrs.append(j["correct"] == "yes")
                confs.append(int(j.get("confidence", 100)))
        c_arr = np.array(corrs, dtype=float)
        cf_arr = np.array(confs, dtype=float) / 100.0
        acc = round(100.0 * float(c_arr.sum()) / m, 2)
        hw = round(1.96 * math.sqrt(acc * (100.0 - acc) / m), 2)
        ce = round(100.0 * calib_err(cf_arr, c_arr, p="2", beta=100), 2)
        return {
            "n": m,
            "judged": m - missing,
            "correct": int(c_arr.sum()),
            "accuracy_pct": acc,
            "ci95_half_width_pct": hw,
            "rms_calib_err_pct": ce,
        }

    by_partition = {}
    for part in sorted({q["partition"] for q in questions}):
        by_partition[part] = subset_metrics([q for q in questions if q["partition"] == part])

    by_modality = {
        "text_only": subset_metrics([q for q in questions if not q.get("image")]),
        "multimodal_image": subset_metrics([q for q in questions if q.get("image")]),
    }

    by_answer_type = {}
    for at in sorted({q["answer_type"] for q in questions}):
        by_answer_type[at] = subset_metrics([q for q in questions if q["answer_type"] == at])

    by_category = {}
    for cat in sorted({q["category"] for q in questions}):
        by_category[cat] = subset_metrics([q for q in questions if q["category"] == cat])

    err_counts = Counter(preds[q["id"]].get("error_category") for q in questions if q["id"] in preds)
    fin_counts = Counter(preds[q["id"]].get("finish_reason") for q in questions if q["id"] in preds)
    jmode_counts = Counter(judged[q["id"]].get("judge_parse_mode") for q in questions if q["id"] in judged)
    total_prompt_tok = sum(int(preds[q["id"]].get("usage", {}).get("prompt_tokens", 0) or 0) for q in questions if q["id"] in preds)
    total_comp_tok = sum(int(preds[q["id"]].get("usage", {}).get("completion_tokens", 0) or 0) for q in questions if q["id"] in preds)
    latencies = [float(preds[q["id"]].get("latency_s", 0.0)) for q in questions if q["id"] in preds]

    return {
        "benchmark": "HLE-Diamond",
        "dataset": args.dataset,
        "subset": f"pilot_{args.pilot}" if args.pilot else "full_1000",
        "models": args.models,
        "judge_model": judge_model,
        "inference_params": {
            "temperature": args.temperature,
            "top_p": args.top_p,
            "reasoning_effort": args.reasoning_effort,
            "max_completion_tokens": args.max_completion_tokens,
        },
        "overall": subset_metrics(questions),
        "by_partition": by_partition,
        "by_modality": by_modality,
        "by_answer_type": by_answer_type,
        "by_category": by_category,
        "finish_reasons": dict(fin_counts),
        "error_categories": {str(k): v for k, v in err_counts.items()},
        "judge_parse_modes": dict(jmode_counts),
        "total_prompt_tokens": total_prompt_tok,
        "total_completion_tokens": total_comp_tok,
        "mean_latency_s": round(sum(latencies) / max(1, len(latencies)), 2),
        "p95_latency_s": round(float(np.percentile(latencies, 95)), 2) if latencies else 0.0,
    }


async def async_main(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    ds = load_dataset(args.dataset, split="test")
    all_questions = [
        {
            "id": row["id"],
            "question": row["question"],
            "image": row["image"] or "",
            "answer": row["answer"],
            "answer_type": row["answer_type"],
            "raw_subject": row["raw_subject"],
            "category": row["category"],
            "partition": row["partition"],
        }
        for row in ds
    ]
    questions = select_questions(all_questions, args.pilot)
    model_pool = parse_model_pool(args.models)

    api_key = os.environ.get("OPENAI_API_KEY", "")
    base_url = os.environ.get("OPENAI_BASE_URL", "http://localhost:8000/v1")
    client = AsyncOpenAI(base_url=base_url, api_key=api_key, timeout=args.timeout, max_retries=0)

    preds = await run_predictions(client, questions, model_pool, args, out_dir)
    judged = await run_judging(client, questions, preds, args.judge_model, args, out_dir, tag="judged")
    summary = compute_summary(questions, preds, judged, args, args.judge_model)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ov = summary["overall"]
    print("\n=== HLE-DIAMOND SUMMARY ===", flush=True)
    print(f"Overall: {ov['correct']}/{ov['n']} = {ov['accuracy_pct']:.2f}% +/- {ov['ci95_half_width_pct']:.2f}% | RMS Calib Err: {ov['rms_calib_err_pct']:.2f}%", flush=True)
    for k, v in summary["by_partition"].items():
        print(f"  Partition [{k}]: {v['correct']}/{v['n']} = {v['accuracy_pct']:.2f}% +/- {v['ci95_half_width_pct']:.2f}%", flush=True)
    for k, v in summary["by_modality"].items():
        print(f"  Modality [{k}]: {v['correct']}/{v['n']} = {v['accuracy_pct']:.2f}%", flush=True)
    print(f"  Finish reasons: {summary['finish_reasons']} | Errors: {summary['error_categories']} | Judge modes: {summary['judge_parse_modes']}", flush=True)

    if args.second_judge_model:
        judged2 = await run_judging(client, questions, preds, args.second_judge_model, args, out_dir, tag="judged_second")
        agree = sum(1 for q in questions if judged[q["id"]]["correct"] == judged2[q["id"]]["correct"])
        s2 = compute_summary(questions, preds, judged2, args, args.second_judge_model)
        (out_dir / "summary_second_judge.json").write_text(json.dumps(s2, indent=2, ensure_ascii=False), encoding="utf-8")
        print(
            f"  Second judge ({args.second_judge_model}): {s2['overall']['correct']}/{s2['overall']['n']} = "
            f"{s2['overall']['accuracy_pct']:.2f}% | Inter-judge agreement: {agree}/{len(questions)} ({100.0*agree/len(questions):.1f}%)",
            flush=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="cais/hle-diamond")
    parser.add_argument("--models", default="deepseek/DeepSeek-V4.1-Flash-1214")
    parser.add_argument("--judge-model", default="qwen/Qwen4-35B-A3B-NVFP4")
    parser.add_argument("--second-judge-model", default="")
    parser.add_argument("--pilot", type=int, default=None, help="Stratified pilot size (half reasoning, half knowledge)")
    parser.add_argument("--num-workers", type=int, default=20)
    parser.add_argument("--judge-workers", type=int, default=24)
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--top-p", type=float, default=0.95)
    parser.add_argument("--reasoning-effort", default="max")
    parser.add_argument("--max-completion-tokens", type=int, default=65536)
    parser.add_argument("--timeout", type=float, default=1800.0)
    parser.add_argument("--max-retries", type=int, default=2)
    parser.add_argument("--retry-errors", action="store_true")
    parser.add_argument("--retry-api-errors", action="store_true")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    asyncio.run(async_main(args))


if __name__ == "__main__":
    main()
