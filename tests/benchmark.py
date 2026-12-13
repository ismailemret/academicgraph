from __future__ import annotations

import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path

from src.algorithms import (
    compute_similarities_inverted_index,
    compute_similarities_naive,
)
from src.models import Academician


def generate_synthetic_dataset(num_academicians: int, seed: int = 42) -> list[Academician]:
    rng = random.Random(seed)
    field_pool = [f"Research_Topic_{idx:03d}" for idx in range(250)]
    academicians: list[Academician] = []
    for i in range(num_academicians):
        k = rng.randint(2, 5)
        chosen_fields = rng.sample(field_pool, k=k)
        academicians.append(
            Academician(
                acad_id=f"synth_{i:05d}",
                name=f"Researcher {i}",
                title="Prof. Dr.",
                university=f"University {i % 41}",
                department="Computer Science",
                fields=chosen_fields,
            )
        )
    return academicians


def measure_pair(academicians: list[Academician]) -> tuple[float, float, int]:
    t0 = time.perf_counter()
    res_naive = compute_similarities_naive(academicians)
    t_naive = time.perf_counter() - t0

    t1 = time.perf_counter()
    res_inv = compute_similarities_inverted_index(academicians)
    t_inv = time.perf_counter() - t1

    # Confirm both methods return the same number of pairs before comparing timings.
    assert len(res_naive) == len(res_inv), "Mismatch between naive and inverted index outputs!"
    return t_naive, t_inv, len(res_inv)


def log_results_to_markdown(rows: list[dict[str, object]], log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    lines = [
        f"## Benchmark Run ({timestamp})",
        "",
        "| Dataset | N | Matching Pairs | Naive Brute-Force (s) | Inverted Index (s) | Speedup |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        lines.append(
            f"| {r['dataset']} | {r['n']} | {r['pairs']} | "
            f"{r['naive_s']:.6f} | {r['inv_s']:.6f} | {r['speedup']:.2f}x |"
        )
    lines.append("")

    if not log_path.exists():
        header = "# Automated Similarity Benchmark Log\n\n"
        log_path.write_text(header + "\n".join(lines), encoding="utf-8")
    else:
        with log_path.open("a", encoding="utf-8") as f:
            f.write("\n" + "\n".join(lines))


def run_benchmarks(save_log: bool = True) -> None:
    print(f"{'Dataset':<22} | {'N':>6} | {'Pairs':>8} | {'Naive (s)':>11} | {'InvIdx (s)':>11} | {'Speedup':>8}")
    print("-" * 80)

    logged_rows: list[dict[str, object]] = []

    processed_path = Path("data/processed/academicians.json")
    if processed_path.exists():
        raw_records = json.loads(processed_path.read_text(encoding="utf-8"))
        real_acads = [Academician.from_dict(r) for r in raw_records]
        t_naive, t_inv, pairs = measure_pair(real_acads)
        speedup = (t_naive / t_inv) if t_inv > 0 else 0.0
        print(
            f"{'processed/json':<22} | {len(real_acads):>6} | {pairs:>8} | "
            f"{t_naive:>11.6f} | {t_inv:>11.6f} | {speedup:>7.2f}x"
        )
        logged_rows.append(
            {
                "dataset": "processed/json",
                "n": len(real_acads),
                "pairs": pairs,
                "naive_s": t_naive,
                "inv_s": t_inv,
                "speedup": speedup,
            }
        )

    for n in (100, 500, 1000, 2000):
        synth = generate_synthetic_dataset(n)
        t_naive, t_inv, pairs = measure_pair(synth)
        speedup = (t_naive / t_inv) if t_inv > 0 else 0.0
        print(
            f"{f'synthetic_{n}':<22} | {n:>6} | {pairs:>8} | "
            f"{t_naive:>11.6f} | {t_inv:>11.6f} | {speedup:>7.2f}x"
        )
        logged_rows.append(
            {
                "dataset": f"synthetic_{n}",
                "n": n,
                "pairs": pairs,
                "naive_s": t_naive,
                "inv_s": t_inv,
                "speedup": speedup,
            }
        )

    if save_log:
        log_results_to_markdown(logged_rows, Path("docs/benchmark_results.md"))
        print("\n[LOG] Results saved to docs/benchmark_results.md")


if __name__ == "__main__":
    run_benchmarks()