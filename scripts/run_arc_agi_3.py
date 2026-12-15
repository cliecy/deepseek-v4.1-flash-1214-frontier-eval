#!/usr/bin/env python3
"""Canonical ARC-AGI-3 multimodal interactive evaluation runner for DeepSeek-V4.1-Flash-1214.

Uses the official `arc_agi` SDK (`arcprize/ARC-AGI`) for local environment execution and
canonical RHAE / human-baseline scorecard computation (`arc.get_scorecard()`), with a
zero-prior multimodal tool-calling agent faithfully modeled on `arcprize/ARC-AGI-3-Agents`
(`MultiModalLLM` + `ReasoningAgent`). Zero game-specific rules or hints are provided.
"""

from __future__ import annotations

import argparse
import base64
import collections
import concurrent.futures
import io
import json
import os
import re
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from arcengine import GameAction, GameState
import arc_agi
from openai import OpenAI
from PIL import Image, ImageDraw

# Official ARC-AGI-3 16-color palette (from arcprize/ARC-AGI-3-Agents multimodal.py)
PALETTE: List[Tuple[int, int, int, int]] = [
    (0xFF, 0xFF, 0xFF, 0xFF),  # 0 White
    (0xCC, 0xCC, 0xCC, 0xFF),  # 1 Off-white
    (0x99, 0x99, 0x99, 0xFF),  # 2 Neutral light
    (0x66, 0x66, 0x66, 0xFF),  # 3 Neutral
    (0x33, 0x33, 0x33, 0xFF),  # 4 Off-black
    (0x00, 0x00, 0x00, 0xFF),  # 5 Black
    (0xE5, 0x3A, 0xA3, 0xFF),  # 6 Magenta
    (0xFF, 0x7B, 0xCC, 0xFF),  # 7 Magenta light
    (0xF9, 0x3C, 0x31, 0xFF),  # 8 Red
    (0x1E, 0x93, 0xFF, 0xFF),  # 9 Blue
    (0x88, 0xD8, 0xF1, 0xFF),  # 10 Blue light
    (0xFF, 0xDC, 0x00, 0xFF),  # 11 Yellow
    (0xFF, 0x85, 0x1B, 0xFF),  # 12 Orange
    (0x92, 0x12, 0x31, 0xFF),  # 13 Maroon
    (0x4F, 0xCC, 0x30, 0xFF),  # 14 Green
    (0xA3, 0x56, 0xD6, 0xFF),  # 15 Purple
]

COLOR_NAMES = [
    "0:White", "1:OffWhite", "2:LightGray", "3:Gray",
    "4:DarkGray", "5:Black", "6:Magenta", "7:LightMagenta",
    "8:Red", "9:Blue", "10:LightBlue", "11:Yellow",
    "12:Orange", "13:Maroon", "14:Green", "15:Purple",
]

ACTION_DESCRIPTIONS: Dict[int, str] = {
    1: "ACTION1 (simple input 1, e.g., Up/W)",
    2: "ACTION2 (simple input 2, e.g., Down/S)",
    3: "ACTION3 (simple input 3, e.g., Left/A)",
    4: "ACTION4 (simple input 4, e.g., Right/D)",
    5: "ACTION5 (simple input 5, e.g., Interact/Space/Enter)",
    6: "ACTION6 (click/point at grid coordinates x in 0..63, y in 0..63; top-left is (0,0), x increases right, y increases down)",
    7: "ACTION7 (simple input 7, e.g., Undo)",
}

SYSTEM_PROMPT = """You are an autonomous interactive reasoning agent playing an unknown turn-based visual game on a 64x64 pixel grid (values 0..15).
You have NO prior instructions about the game's rules or objectives. You must discover how the environment works purely through active experimentation and careful observation of how the grid responds to your actions.

Objective:
- Complete all levels (reach state WIN) using as few actions as possible while avoiding GAME_OVER.
- Score is computed from level completions weighted by action efficiency relative to human baselines.

Protocol:
- Each turn you see the current rendered 64x64 grid (with coordinate rulers 0..63 on top and left; top-left is x=0, y=0; x increases right, y increases down), plus the pixel-change diff from your previous action (changed pixels highlighted in bright red on black) and exact factual diff coordinates.
- Call the `take_action` tool ONCE per turn to execute one legal action from the available action list.
- Maintain concise, accurate `hypothesis` and `notes` fields in your tool call so your discoveries about controls, objects, mechanics, and progress persist cleanly across turns.
- If an action produces 0 pixel changes, do NOT blindly repeat it—update your hypothesis and try a different direction, action, or click target.
- Only call RESET if you believe you are genuinely stuck in an unrecoverable state."""


def render_grid_with_ruler(grid: np.ndarray, scale: int = 4, margin: int = 24) -> Image.Image:
    """Render 64x64 int grid with official 16-color palette and 0..63 coordinate axes."""
    h, w = grid.shape
    raw = bytearray()
    for y in range(h):
        for x in range(w):
            v = int(grid[y, x])
            raw.extend(PALETTE[v if 0 <= v < 16 else 0])
    core = Image.frombytes("RGBA", (w, h), bytes(raw)).resize((w * scale, h * scale), Image.Resampling.NEAREST)

    canvas = Image.new("RGB", (w * scale + margin, h * scale + margin), (24, 24, 24))
    canvas.paste(core.convert("RGB"), (margin, margin))
    draw = ImageDraw.Draw(canvas)

    # Light grid ticks every 8 pixels along top & left ruler
    for coord in (0, 8, 16, 24, 32, 40, 48, 56, 63):
        px = margin + coord * scale
        draw.line([(px, margin - 4), (px, margin)], fill=(200, 200, 200))
        draw.text((max(margin, px - 6), 4), str(coord), fill=(220, 220, 220))
        py = margin + coord * scale
        draw.line([(margin - 4, py), (margin, py)], fill=(200, 200, 200))
        draw.text((2, max(margin, py - 5)), str(coord), fill=(220, 220, 220))
    return canvas


def render_diff_image(prev_grid: np.ndarray, curr_grid: np.ndarray, scale: int = 4, margin: int = 24) -> Image.Image:
    h, w = curr_grid.shape
    diff_mask = prev_grid != curr_grid
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    arr[diff_mask] = (255, 40, 40)
    core = Image.fromarray(arr).resize((w * scale, h * scale), Image.Resampling.NEAREST)
    canvas = Image.new("RGB", (w * scale + margin, h * scale + margin), (24, 24, 24))
    canvas.paste(core, (margin, margin))
    draw = ImageDraw.Draw(canvas)
    for coord in (0, 16, 32, 48, 63):
        px = margin + coord * scale
        draw.text((max(margin, px - 6), 4), str(coord), fill=(180, 180, 180))
        py = margin + coord * scale
        draw.text((2, max(margin, py - 5)), str(coord), fill=(180, 180, 180))
    return canvas


def img_to_data_url(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def summarize_grid_objects(grid: np.ndarray) -> str:
    """Compact factual summary of color counts and bounding boxes (zero game rules)."""
    vals, counts = np.unique(grid, return_counts=True)
    order = np.argsort(-counts)
    parts = []
    for idx in order[:10]:
        v = int(vals[idx])
        c = int(counts[idx])
        ys, xs = np.where(grid == v)
        parts.append(
            f"{COLOR_NAMES[v]}:{c}px(x:{int(xs.min())}..{int(xs.max())},y:{int(ys.min())}..{int(ys.max())})"
        )
    return "; ".join(parts)


def summarize_diff(prev_grid: np.ndarray, curr_grid: np.ndarray) -> str:
    ys, xs = np.where(prev_grid != curr_grid)
    n = len(xs)
    if n == 0:
        return "0 pixels changed (frame identical to previous step)."
    trans = collections.Counter(zip(prev_grid[ys, xs].tolist(), curr_grid[ys, xs].tolist()))
    top_trans = ", ".join(f"{a}->{b}:{cnt}" for (a, b), cnt in trans.most_common(6))
    return (
        f"{n} pixels changed; bbox x:{int(xs.min())}..{int(xs.max())}, y:{int(ys.min())}..{int(ys.max())}; "
        f"top transitions: {top_trans}"
    )


def build_tool_schema(avail_action_ids: List[int]) -> List[Dict[str, Any]]:
    allowed = [f"ACTION{a}" for a in avail_action_ids if 1 <= a <= 7] + ["RESET"]
    return [
        {
            "type": "function",
            "function": {
                "name": "take_action",
                "description": "Execute one legal game action and update your persistent hypothesis and notes.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": allowed,
                            "description": "The action to execute.",
                        },
                        "x": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 63,
                            "description": "Required integer X coordinate (0..63) when action is ACTION6.",
                        },
                        "y": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 63,
                            "description": "Required integer Y coordinate (0..63) when action is ACTION6.",
                        },
                        "hypothesis": {
                            "type": "string",
                            "description": "Concise current hypothesis about the game's mechanics and immediate goal.",
                        },
                        "notes": {
                            "type": "string",
                            "description": "Concise persistent memory of confirmed rules, tested actions, and spatial layout (carried to future turns).",
                        },
                    },
                    "required": ["action", "hypothesis", "notes"],
                },
            },
        }
    ]


def parse_action_fallback(text: str, allowed: List[str]) -> Optional[Dict[str, Any]]:
    """Fallback parser if model replies in text JSON instead of a tool call."""
    if not text:
        return None
    for pat in [r"```json\s*(\{.*?\})\s*```", r"(\{[^{}]*\"action\"[^{}]*\})"]:
        m = re.search(pat, text, flags=re.S | re.I)
        if m:
            try:
                obj = json.loads(m.group(1))
                if isinstance(obj, dict) and obj.get("action") in allowed:
                    return obj
            except Exception:
                pass
    for act in allowed:
        if re.search(rf"\b{re.escape(act)}\b", text):
            out: Dict[str, Any] = {"action": act, "hypothesis": "", "notes": ""}
            if act == "ACTION6":
                mx = re.search(r'"?x"?\s*[:=]\s*(\d+)', text)
                my = re.search(r'"?y"?\s*[:=]\s*(\d+)', text)
                if mx and my:
                    out["x"] = max(0, min(63, int(mx.group(1))))
                    out["y"] = max(0, min(63, int(my.group(1))))
            return out
    return None


def play_single_game(
    game_id: str,
    *,
    env_dir: Path,
    out_dir: Path,
    base_url: str,
    api_key: str,
    model: str,
    max_actions: int,
    reasoning_effort: str,
    temperature: float,
    top_p: float,
    max_tokens: int,
    timeout_s: float,
    max_retries: int,
) -> Dict[str, Any]:
    t_game_start = time.monotonic()
    client = OpenAI(base_url=base_url, api_key=api_key, timeout=timeout_s)

    # Clean isolated Arcade per game so scorecard is clean & thread-safe
    os.environ.pop("ARC_BASE_URL", None)
    arc = arc_agi.Arcade(arc_base_url="https://arcprize.org", environments_dir=str(env_dir))
    env = arc.make(game_id)
    if env is None:
        raise RuntimeError(f"arc.make({game_id!r}) returned None")

    obs = env.reset()
    curr_grid = np.asarray(obs.frame[-1], dtype=np.int8)
    prev_grid: Optional[np.ndarray] = None

    avail = list(obs.available_actions) if obs.available_actions else [a.value for a in env.action_space]
    allowed_names = [f"ACTION{a}" for a in avail if 1 <= a <= 7] + ["RESET"]
    tools = build_tool_schema(avail)
    avail_desc = "\n".join(f"- {ACTION_DESCRIPTIONS.get(a, f'ACTION{a}')}" for a in avail) + "\n- RESET (restart current level)"

    trajectory: List[Dict[str, Any]] = []
    recent_log: List[str] = []
    persistent_notes = "(none yet)"
    persistent_hypothesis = "(none yet)"

    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_reasoning_tokens = 0
    total_retries = 0
    error_counts: Dict[str, int] = collections.Counter()
    auto_resets = 0
    model_resets = 0
    no_change_steps = 0
    actions_taken = 0

    for step in range(max_actions):
        if obs.state == GameState.WIN:
            break

        # If GAME_OVER, automatically RESET (matching official MultiModalLLM protocol)
        if obs.state == GameState.GAME_OVER:
            prev_grid = curr_grid.copy()
            obs = env.reset()
            curr_grid = np.asarray(obs.frame[-1], dtype=np.int8)
            auto_resets += 1
            recent_log.append(f"Step {step}: GAME_OVER triggered -> auto RESET (levels_completed={obs.levels_completed}/{obs.win_levels})")
            trajectory.append({
                "step": step,
                "auto_reset": True,
                "state_after": obs.state.name,
                "levels_completed": int(obs.levels_completed),
            })
            continue

        # Update available actions if level changed
        if obs.available_actions:
            avail = list(obs.available_actions)
            allowed_names = [f"ACTION{a}" for a in avail if 1 <= a <= 7] + ["RESET"]
            tools = build_tool_schema(avail)
            avail_desc = "\n".join(f"- {ACTION_DESCRIPTIONS.get(a, f'ACTION{a}')}" for a in avail) + "\n- RESET (restart current level)"

        curr_img = render_grid_with_ruler(curr_grid)
        content_blocks: List[Dict[str, Any]] = []

        if prev_grid is not None:
            diff_img = render_diff_image(prev_grid, curr_grid)
            diff_text = summarize_diff(prev_grid, curr_grid)
            content_blocks.append({"type": "text", "text": "Image 1: Current 64x64 frame (with 0..63 x/y coordinate rulers). Image 2: Pixels changed since last action (red on black)."})
            content_blocks.append({"type": "image_url", "image_url": {"url": img_to_data_url(curr_img)}})
            content_blocks.append({"type": "image_url", "image_url": {"url": img_to_data_url(diff_img)}})
        else:
            diff_text = "Initial frame (no previous action yet)."
            content_blocks.append({"type": "text", "text": "Image 1: Initial 64x64 frame (with 0..63 x/y coordinate rulers)."})
            content_blocks.append({"type": "image_url", "image_url": {"url": img_to_data_url(curr_img)}})

        history_str = "\n".join(recent_log[-12:]) if recent_log else "(none yet)"
        state_text = (
            f"Game: {game_id} | Action {actions_taken}/{max_actions} | State: {obs.state.name} | "
            f"Levels completed: {obs.levels_completed}/{obs.win_levels} | Frames in last step: {len(obs.frame)}\n\n"
            f"Available legal actions:\n{avail_desc}\n\n"
            f"Last-action pixel diff: {diff_text}\n"
            f"Current color summary: {summarize_grid_objects(curr_grid)}\n\n"
            f"Your persistent hypothesis: {persistent_hypothesis}\n"
            f"Your persistent notes:\n{persistent_notes}\n\n"
            f"Recent action history (last 12):\n{history_str}\n\n"
            "Call `take_action` once with your next legal action."
        )
        content_blocks.append({"type": "text", "text": state_text})

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content_blocks},
        ]

        # Call DeepSeek-V4.1-Flash-1214 with retries
        resp = None
        last_err = None
        step_retries = 0
        t0 = time.monotonic()
        for attempt in range(max_retries):
            try:
                kwargs: Dict[str, Any] = {
                    "model": model,
                    "messages": messages,
                    "tools": tools,
                    "tool_choice": "auto",
                    "temperature": temperature,
                    "top_p": top_p,
                    "max_tokens": max_tokens,
                }
                if reasoning_effort:
                    kwargs["extra_body"] = {"reasoning_effort": reasoning_effort}
                resp = client.chat.completions.create(**kwargs)
                break
            except Exception as e:
                last_err = f"{type(e).__name__}: {e}"
                step_retries += 1
                total_retries += 1
                time.sleep(min(30.0, 2.0 * (2 ** attempt)))
        latency_s = round(time.monotonic() - t0, 3)

        if resp is None:
            error_counts["api_error"] += 1
            trajectory.append({
                "step": step,
                "error": last_err,
                "error_category": "harness_api_error",
                "retries": step_retries,
                "latency_s": latency_s,
            })
            break

        usage = resp.usage
        p_tok = int(getattr(usage, "prompt_tokens", 0) or 0)
        c_tok = int(getattr(usage, "completion_tokens", 0) or 0)
        r_tok = 0
        if usage and getattr(usage, "completion_tokens_details", None):
            r_tok = int(getattr(usage.completion_tokens_details, "reasoning_tokens", 0) or 0)
        total_prompt_tokens += p_tok
        total_completion_tokens += c_tok
        total_reasoning_tokens += r_tok

        choice = resp.choices[0]
        msg = choice.message
        raw_content = msg.content or ""
        raw_reasoning = getattr(msg, "reasoning_content", None) or ""

        parsed_args: Optional[Dict[str, Any]] = None
        parse_mode = "tool_call"
        if msg.tool_calls:
            tc = msg.tool_calls[0]
            try:
                parsed_args = json.loads(tc.function.arguments or "{}")
            except Exception:
                parse_mode = "tool_json_error"
                error_counts["tool_json_error"] += 1
                parsed_args = parse_action_fallback(tc.function.arguments or "", allowed_names)
        elif choice.finish_reason == "length":
            parse_mode = "length_truncation"
            error_counts["length_truncation"] += 1
            parsed_args = None
        else:
            parse_mode = "text_fallback"
            error_counts["no_tool_call"] += 1
            parsed_args = parse_action_fallback(raw_content, allowed_names)

        if not parsed_args or parsed_args.get("action") not in allowed_names:
            error_counts["invalid_action"] += 1
            # Deterministic safe fallback to first legal non-RESET action to avoid harness crash
            fallback_act = allowed_names[0]
            parsed_args = {
                "action": fallback_act,
                "x": 32,
                "y": 32,
                "hypothesis": persistent_hypothesis,
                "notes": persistent_notes,
            }
            if parse_mode != "length_truncation":
                parse_mode = "invalid_fallback"

        act_name = str(parsed_args["action"])
        if parsed_args.get("hypothesis"):
            persistent_hypothesis = str(parsed_args["hypothesis"])[:800]
        if parsed_args.get("notes"):
            persistent_notes = str(parsed_args["notes"])[:1800]

        act_data: Dict[str, Any] = {}
        if act_name == "ACTION6":
            x_val = max(0, min(63, int(parsed_args.get("x", 32))))
            y_val = max(0, min(63, int(parsed_args.get("y", 32))))
            act_data = {"x": x_val, "y": y_val}

        prev_levels = int(obs.levels_completed)
        prev_grid = curr_grid.copy()

        if act_name == "RESET":
            model_resets += 1
            obs = env.reset()
        else:
            ga = GameAction.from_name(act_name)
            obs = env.step(ga, data=act_data)
            actions_taken += 1

        curr_grid = np.asarray(obs.frame[-1], dtype=np.int8)
        changed_px = int(np.sum(prev_grid != curr_grid))
        if changed_px == 0:
            no_change_steps += 1

        level_up = int(obs.levels_completed) > prev_levels
        act_str = f"{act_name}({act_data['x']},{act_data['y']})" if act_name == "ACTION6" else act_name
        outcome_tag = "LEVEL_UP!" if level_up else (obs.state.name if obs.state != GameState.NOT_FINISHED else f"diff={changed_px}px")
        recent_log.append(f"Act {actions_taken}: {act_str} -> {outcome_tag} (lvl {obs.levels_completed}/{obs.win_levels})")

        trajectory.append({
            "step": step,
            "action_idx": actions_taken,
            "action": act_name,
            "action_data": act_data,
            "parse_mode": parse_mode,
            "finish_reason": choice.finish_reason,
            "changed_px": changed_px,
            "levels_before": prev_levels,
            "levels_after": int(obs.levels_completed),
            "state_after": obs.state.name,
            "hypothesis": persistent_hypothesis,
            "notes": persistent_notes,
            "reasoning_preview": raw_reasoning[:600],
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "reasoning_tokens": r_tok,
            "latency_s": latency_s,
            "retries": step_retries,
        })

        if actions_taken > 0 and (actions_taken % 15 == 0 or level_up):
            print(
                f"  [ARC-AGI-3 {game_id}] act={actions_taken}/{max_actions} lvl={obs.levels_completed}/{obs.win_levels} "
                f"last={act_str}->{outcome_tag} mode={parse_mode} c_tok={c_tok} lat={latency_s}s errs={dict(error_counts)}",
                flush=True,
            )

        if obs.state == GameState.WIN:
            break

    sc = arc.get_scorecard()
    sc_dict = sc.model_dump() if sc else {}
    env_entry = sc_dict.get("environments", [{}])[0] if sc_dict.get("environments") else {}
    runtime_s = round(time.monotonic() - t_game_start, 2)

    result = {
        "game_id": game_id,
        "score": float(sc_dict.get("score", 0.0)),
        "levels_completed": int(obs.levels_completed),
        "win_levels": int(obs.win_levels),
        "completed": bool(obs.state == GameState.WIN),
        "final_state": obs.state.name,
        "actions_taken": actions_taken,
        "max_actions": max_actions,
        "auto_resets": auto_resets,
        "model_resets": model_resets,
        "no_change_steps": no_change_steps,
        "prompt_tokens": total_prompt_tokens,
        "completion_tokens": total_completion_tokens,
        "reasoning_tokens": total_reasoning_tokens,
        "total_retries": total_retries,
        "error_counts": dict(error_counts),
        "runtime_s": runtime_s,
        "official_scorecard": sc_dict,
        "environment_summary": env_entry,
    }

    game_out = out_dir / "games" / f"{game_id}.json"
    game_out.parent.mkdir(parents=True, exist_ok=True)
    game_out.write_text(json.dumps({"result": result, "trajectory": trajectory}, indent=2), encoding="utf-8")
    print(
        f"[ARC-AGI-3] {game_id}: score={result['score']:.2f}, levels={result['levels_completed']}/{result['win_levels']}, "
        f"actions={actions_taken}, no_chg={no_change_steps}, errs={dict(error_counts)}, time={runtime_s}s",
        flush=True,
    )
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", nargs="+", default=None, help="Game IDs or prefixes; omit for all 25 public games")
    ap.add_argument("--max-actions", type=int, default=150)
    ap.add_argument("--concurrency", type=int, default=5)
    ap.add_argument("--model", default="deepseek/DeepSeek-V4.1-Flash-1214")
    ap.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "http://localhost:8000/v1"))
    ap.add_argument("--api-key-path", default=os.environ.get("OPENAI_API_KEY_FILE", ""))
    ap.add_argument("--reasoning-effort", default="high")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=1800.0)
    ap.add_argument("--out-dir", default="./runs/arc_agi_3/pilot")
    ap.add_argument("--env-dir", default="./runs/arc_agi_3/env_files")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    env_dir = Path(args.env_dir)
    env_dir.mkdir(parents=True, exist_ok=True)
    api_key = Path(args.api_key_path).read_text().strip()

    # Fetch canonical list of all 25 official public games
    os.environ.pop("ARC_BASE_URL", None)
    arc = arc_agi.Arcade(arc_base_url="https://arcprize.org", environments_dir=str(env_dir))
    all_envs = arc.get_environments()
    all_ids = [e.game_id for e in all_envs]
    if args.games:
        selected = []
        for g in args.games:
            matches = [eid for eid in all_ids if eid == g or eid.startswith(g + "-")]
            if not matches:
                raise ValueError(f"Unknown ARC-AGI-3 public game: {g!r} (available: {all_ids})")
            selected.append(matches[0])
    else:
        selected = all_ids

    print(f"[ARC-AGI-3] Starting evaluation on {len(selected)} games (max_actions={args.max_actions}, concurrency={args.concurrency}, reasoning_effort={args.reasoning_effort}): {selected}", flush=True)

    results: List[Dict[str, Any]] = []
    todo: List[str] = []
    for gid in selected:
        p = out_dir / "games" / f"{gid}.json"
        if args.resume and p.exists():
            rec = json.loads(p.read_text(encoding="utf-8"))["result"]
            results.append(rec)
            print(f"[ARC-AGI-3] RESUMED {gid}: score={rec['score']:.2f}, levels={rec['levels_completed']}/{rec['win_levels']}", flush=True)
        else:
            todo.append(gid)

    if todo:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as ex:
            futs = {
                ex.submit(
                    play_single_game,
                    gid,
                    env_dir=env_dir,
                    out_dir=out_dir,
                    base_url=args.base_url,
                    api_key=api_key,
                    model=args.model,
                    max_actions=args.max_actions,
                    reasoning_effort=args.reasoning_effort,
                    temperature=args.temperature,
                    top_p=args.top_p,
                    max_tokens=args.max_tokens,
                    timeout_s=args.timeout,
                    max_retries=5,
                ): gid
                for gid in todo
            }
            for fut in concurrent.futures.as_completed(futs):
                gid = futs[fut]
                try:
                    results.append(fut.result())
                except Exception as e:
                    print(f"[ARC-AGI-3] FATAL ERROR on {gid}: {e}\n{traceback.format_exc()}", flush=True)
                    results.append({"game_id": gid, "error": str(e), "score": 0.0, "levels_completed": 0, "win_levels": 0})

    results.sort(key=lambda r: selected.index(r["game_id"]) if r["game_id"] in selected else 999)
    n_games = len(results)
    mean_score = round(sum(float(r.get("score", 0.0)) for r in results) / max(1, n_games), 2)
    tot_lvls = sum(int(r.get("levels_completed", 0)) for r in results)
    tot_win_lvls = sum(int(r.get("win_levels", 0)) for r in results)
    games_won = sum(1 for r in results if r.get("completed"))

    summary = {
        "benchmark": "ARC-AGI-3 (Official Public Environments)",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "base_url": args.base_url,
        "inference_config": {
            "reasoning_effort": args.reasoning_effort,
            "temperature": args.temperature,
            "top_p": args.top_p,
            "max_tokens_per_turn": args.max_tokens,
            "max_actions_per_game": args.max_actions,
        },
        "n_games": n_games,
        "total_public_games_available": len(all_ids),
        "mean_official_rhae_score": mean_score,
        "games_won": games_won,
        "total_levels_completed": tot_lvls,
        "total_levels": tot_win_lvls,
        "level_completion_rate_pct": round(100.0 * tot_lvls / max(1, tot_win_lvls), 2),
        "total_prompt_tokens": sum(int(r.get("prompt_tokens", 0)) for r in results),
        "total_completion_tokens": sum(int(r.get("completion_tokens", 0)) for r in results),
        "total_reasoning_tokens": sum(int(r.get("reasoning_tokens", 0)) for r in results),
        "games": results,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\n=== ARC-AGI-3 SUMMARY ({n_games}/{len(all_ids)} games) ===", flush=True)
    print(f"Mean Official RHAE Score: {mean_score:.2f}% | Levels: {tot_lvls}/{tot_win_lvls} ({summary['level_completion_rate_pct']}%) | Games Won: {games_won}/{n_games}", flush=True)


if __name__ == "__main__":
    main()
