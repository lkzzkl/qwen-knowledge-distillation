"""Optional report figures (requires matplotlib).

Run after ``analysis`` (reads ``report_data.json``). Falls back to a short
message when matplotlib is unavailable, so the workflow never hard-fails.
"""

import argparse
import json
from pathlib import Path

ARMS = ("original", "teacher", "sft", "opd")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("report_data.json"))
    parser.add_argument("--out-dir", type=Path, default=Path("plots"))
    args = parser.parse_args()

    report = json.loads(args.data.read_text(encoding="utf-8"))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipping figures "
              "(report_data.json already has the numbers).")
        return

    args.out_dir.mkdir(exist_ok=True)

    # 1) Benchmark pass rates as grouped bars.
    summary = report["benchmark_summary"]
    metrics = ("pass@1", "pass@2", "pass@4")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, benchmark in zip(axes, ("math", "ifeval")):
        rows = [r for r in summary if r["benchmark"] == benchmark]
        x = range(len(ARMS))
        width = 0.26
        for i, metric in enumerate(metrics):
            values = [
                float(next(r for r in rows if r["variant"] == arm)[metric])
                for arm in ARMS
            ]
            ax.bar([xi + (i - 1) * width for xi in x], values, width, label=metric)
        ax.set_xticks(list(x))
        ax.set_xticklabels(ARMS)
        ax.set_title(f"{benchmark.upper()} pass rates")
        ax.set_ylim(0, 1)
        ax.grid(alpha=0.2, axis="y")
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(args.out_dir / "benchmark_pass_rates.png", dpi=200)
    fig.savefig(args.out_dir / "benchmark_pass_rates.pdf")
    plt.close(fig)

    # 2) MATH pass@1 by difficulty level.
    by_level = report["math_by_level"]
    levels = sorted(by_level)
    fig, ax = plt.subplots(figsize=(6, 3.6))
    for arm in ARMS:
        ax.plot(
            levels,
            [by_level[level]["pass_at_1"][arm] for level in levels],
            marker="o",
            label=arm,
        )
    ax.set_xlabel("MATH-500 difficulty level")
    ax.set_ylabel("pass@1")
    ax.set_xticks(levels)
    ax.set_ylim(0, 1)
    ax.grid(alpha=0.2)
    ax.legend()
    fig.tight_layout()
    fig.savefig(args.out_dir / "math_by_level.png", dpi=200)
    fig.savefig(args.out_dir / "math_by_level.pdf")
    plt.close(fig)

    # 3) IFEval transitions as stacked bars.
    transitions = report["ifeval_transitions"]
    categories = ("retained", "lost", "gained", "still_failing")
    fig, ax = plt.subplots(figsize=(5, 3.6))
    bottom = [0, 0]
    for category in categories:
        values = [transitions[adapter][category] for adapter in ("sft", "opd")]
        ax.bar(["sft", "opd"], values, bottom=bottom, label=category)
        bottom = [b + v for b, v in zip(bottom, values)]
    ax.set_ylabel("prompts")
    ax.set_title("IFEval transitions vs original (pass@4)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.2, axis="y")
    fig.tight_layout()
    fig.savefig(args.out_dir / "ifeval_transitions.png", dpi=200)
    fig.savefig(args.out_dir / "ifeval_transitions.pdf")
    plt.close(fig)

    print(f"Saved figures to {args.out_dir}")


if __name__ == "__main__":
    main()
