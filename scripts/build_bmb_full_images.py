#!/usr/bin/env python3
"""
Parallel local image builder for Anthropic/BioMysteryBench-full (90 tasks, v11).
Matches safer-ai/biomysterybench-inspect build_and_push.sh layout verbatim:
  - Pinned rev: b5a889c4757214ec9a6ade876b734f920a7799db
  - Base image: localhost/biomystery:base
  - Target tag: localhost/biomystery-full:<id>
  - Extracts data/<id>.zip into scratch dir, copies into /workspace/data/, removes temp zip+dir immediately.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

from huggingface_hub import hf_hub_download

REPO = "Anthropic/BioMysteryBench-full"
REV = "b5a889c4757214ec9a6ade876b734f920a7799db"
DOCKERFILE = "./repos/biomysterybench-inspect/src/biomysterybench/Dockerfile"
BASE_TAG = "localhost/biomystery:base"
PREFIX = "localhost/biomystery-full:"
SCRATCH_ROOT = Path("/scratch/users/gzou/bmb_full_build")


def image_exists(tag: str) -> bool:
    r = subprocess.run(["docker", "image", "inspect", tag], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0


def build_one(pid: str, build_sem, token: str | None) -> tuple[str, str, float]:
    tag = f"{PREFIX}{pid}"
    t0 = time.time()
    if image_exists(tag):
        return (pid, "skipped_exists", 0.0)

    work_dir = SCRATCH_ROOT / pid
    dl_dir = SCRATCH_ROOT / "dl_cache" / pid
    shutil.rmtree(work_dir, ignore_errors=True)
    shutil.rmtree(dl_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    dl_dir.mkdir(parents=True, exist_ok=True)

    try:
        zip_path = hf_hub_download(
            REPO,
            f"data/{pid}.zip",
            repo_type="dataset",
            revision=REV,
            token=token,
            cache_dir=str(dl_dir),
        )
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(work_dir)
        # Drop downloaded zip immediately to save scratch space
        shutil.rmtree(dl_dir, ignore_errors=True)

        # Serialize docker build slightly to avoid Podman storage lock contention
        with build_sem:
            cmd = [
                "docker", "build",
                "-f", DOCKERFILE,
                "--build-arg", f"BASE={BASE_TAG}",
                "-t", tag,
                str(work_dir),
            ]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                return (pid, f"build_failed: {(r.stderr or r.stdout)[-300:]}", round(time.time() - t0, 1))
        return (pid, "built", round(time.time() - t0, 1))
    except Exception as e:
        return (pid, f"error: {type(e).__name__}: {str(e)[:250]}", round(time.time() - t0, 1))
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)
        shutil.rmtree(dl_dir, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dl-workers", type=int, default=4)
    parser.add_argument("--build-concurrency", type=int, default=2)
    parser.add_argument("--limit", type=int, default=0, help="0 = all 90 problems")
    args = parser.parse_args()

    token = os.environ.get("HF_TOKEN") or None
    if token is None:
        tok_file = Path.home() / ".cache/huggingface/token"
        if tok_file.exists():
            token = tok_file.read_text().strip()

    SCRATCH_ROOT.mkdir(parents=True, exist_ok=True)
    csv_path = hf_hub_download(
        REPO, "problems.csv", repo_type="dataset", revision=REV, token=token,
        cache_dir="./hf_cache/hub",
    )
    with open(csv_path, newline="", encoding="utf-8") as f:
        pids = [row["id"] for row in csv.DictReader(f)]
    if args.limit > 0:
        pids = pids[: args.limit]

    print(f"[BMB-full builder] Target: {len(pids)} images ({PREFIX}<id>), dl_workers={args.dl_workers}, build_concurrency={args.build_concurrency}", flush=True)

    import threading
    build_sem = threading.Semaphore(args.build_concurrency)
    done = 0
    built = 0
    skipped = 0
    failed = []
    t_start = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.dl_workers) as ex:
        futs = {ex.submit(build_one, pid, build_sem, token): pid for pid in pids}
        for fut in concurrent.futures.as_completed(futs):
            pid, status, dt = fut.result()
            done += 1
            if status == "built":
                built += 1
            elif status == "skipped_exists":
                skipped += 1
            else:
                failed.append((pid, status))
            if done % 5 == 0 or status not in ("built", "skipped_exists") or done == len(pids):
                print(
                    f"  [BMB-full builder] {done}/{len(pids)} last={pid} status={status} ({dt}s) | built={built} skip={skipped} fail={len(failed)} elapsed={round(time.time()-t_start,1)}s",
                    flush=True,
                )

    print(f"[BMB-full builder] FINISHED: built={built}, skipped={skipped}, failed={len(failed)}", flush=True)
    if failed:
        for pid, st in failed:
            print(f"  FAILED {pid}: {st}", flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
