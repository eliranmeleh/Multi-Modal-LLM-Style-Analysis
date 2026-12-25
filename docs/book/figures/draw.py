"""Draw the two figures of chapter 7 from the committed run directories.

From the root of the repository: ``python docs/book/figures/draw.py [output folder]``. The default is
this folder. No model call.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import yaml

from mmlsa.pipeline.classify import otsu_exact

ROOT = Path(__file__).resolve().parents[3]
RECORD = ROOT / "runs" / "20261216T1757-ff6f0132-s20260731-full"  # docs/RESULTS.md F-21
LONGER = ROOT / "runs" / "20261224T0913-0686a34e-s20260731-full"  # docs/RESULTS.md F-26
SUSPICIOUS, AUTHENTIC = "#f47230", "#257de0"  # the colours of the run figures
INK, MUTED = "#191919", "#666666"


def read_scores(run: Path) -> list[dict[str, str]]:
    """The rows of a run's ``scores.csv``."""
    with (run / "scores.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def run_columns(row: dict[str, str]) -> list[str]:
    """The names of the columns that hold one run's score each, in the order of the runs."""
    names = [name for name in row if name.startswith("s_") and name[2:].isdigit()]
    return sorted(names, key=lambda name: int(name[2:]))


def short(title: str) -> str:
    """A title that fits beside the axis."""
    return title.split(", Prince")[0]


def draw_scores(target: Path) -> None:
    """Figure 1: every creation's distance from ``tau`` in both runs, side by side."""
    cases = yaml.safe_load((ROOT / "data" / "consensus_cases.yaml").read_text(encoding="utf-8"))
    consensus = {case["id"] for case in cases["cases"]}
    panels = []
    for run in (RECORD, LONGER):
        tau = json.loads((run / "threshold.json").read_text(encoding="utf-8"))["tau"]
        panel = {}
        for row in read_scores(run):
            single = [float(row[name]) / tau - 1 for name in run_columns(row) if row[name]]
            panel[row["creation_id"]] = {
                "title": short(row["title"]),
                "score": float(row["score_mean"]) / tau - 1,
                "low": min(single),
                "high": max(single),
                "suspicious": row["label"] == "suspicious",
                "runs": len(single),
            }
        panels.append(panel)
    first = panels[0]
    order = sorted(first, key=lambda name: first[name]["score"])
    widest = max(
        abs(row[end]) for panel in panels for row in panel.values() for end in ("low", "high")
    )

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.6})
    layout = {"wspace": 0.04, "left": 0.27, "right": 0.985, "top": 0.93, "bottom": 0.06}
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 7.3), sharey=True, gridspec_kw=layout)
    for ax, panel, words, note in zip(
        axes, panels, (400, 800), (" (run of record)", ""), strict=True
    ):
        ax.axvline(0, color=INK, lw=0.9, zorder=1)
        ax.grid(axis="x", color="#e5e7eb", lw=0.5)
        ax.set_axisbelow(True)
        for height, name in enumerate(order):
            row = panel[name]
            colour = SUSPICIOUS if row["suspicious"] else AUTHENTIC
            ax.plot(
                [row["low"] * 100, row["high"] * 100],
                [height, height],
                color=colour,
                lw=1,
                alpha=0.45,
                solid_capstyle="round",
                zorder=2,
            )
            ax.plot(
                row["score"] * 100,
                height,
                "o",
                ms=4.2,
                mfc=colour if row["suspicious"] else "white",
                mec=colour,
                mew=1,
                zorder=3,
            )
        n_runs = next(iter(panel.values()))["runs"]
        ax.set_title(
            f"{words} words, {n_runs} runs{note}",
            fontsize=7.6,
            color=INK,
            fontweight="bold",
            pad=14,
        )
        ax.set_xlim(-105, widest * 100 + 8)
        ax.set_ylim(-0.8, 48.8)
        ax.text(-2, 49.15, "authentic", ha="right", va="bottom", color=AUTHENTIC, fontsize=6.6)
        ax.text(2, 49.15, "suspicious", ha="left", va="bottom", color=SUSPICIOUS, fontsize=6.6)
        ax.set_xticks([-50, 0, 100, 200], ["-50%", "$\\tau$", "+100%", "+200%"])
        ax.tick_params(length=0, colors=MUTED)
        for spine in ax.spines.values():
            spine.set_visible(False)
    labels = [first[name]["title"] + (" *" if name in consensus else "") for name in order]
    axes[0].set_yticks(range(len(order)), labels, color=INK)
    fig.text(
        0.56,
        0.017,
        "score, in per cent above or below $\\tau$. The line spans the scores of the single runs."
        "     * co-authorship consensus case",
        ha="center",
        color=MUTED,
        fontsize=6.6,
    )
    fig.savefig(target, dpi=220)
    plt.close(fig)


def draw_runs(target: Path) -> None:
    """Figure 2: the creations labelled suspicious when the first m runs are averaged."""
    rows = read_scores(LONGER)
    names = run_columns(rows[0])
    scores = {short(row["title"]): [float(row[name]) for name in names] for row in rows}
    flagged = []
    for m in range(1, len(names) + 1):
        averages = {title: mean(values[:m]) for title, values in scores.items()}
        tau = otsu_exact(list(averages.values())).tau
        flagged.append({title for title, value in averages.items() if value > tau})
    order = sorted(set().union(*flagged), key=lambda title: mean(scores[title]))

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.8})
    fig, ax = plt.subplots(figsize=(6.3, 0.5 + 0.165 * len(order)))
    for height, title in enumerate(order):
        for m, suspicious in enumerate(flagged, 1):
            on = title in suspicious
            ax.plot(
                m,
                height,
                "s",
                ms=6.4,
                mfc=SUSPICIOUS if on else "white",
                mec=SUSPICIOUS if on else "#d0d0d0",
                mew=0.8,
            )
    ax.set_yticks(range(len(order)), order)
    ax.set_xticks(range(1, len(names) + 1))
    ax.set_xlim(0.3, len(names) + 0.7)
    ax.set_ylim(-0.7, len(order) - 0.3)
    ax.set_xlabel("number of runs averaged", color=MUTED)
    ax.tick_params(length=0, colors=MUTED)
    ax.tick_params(axis="y", labelcolor=INK)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.tight_layout(pad=0.4)
    fig.savefig(target, dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    folder.mkdir(parents=True, exist_ok=True)
    draw_scores(folder / "fig1_scores.png")
    draw_runs(folder / "fig2_runs.png")
    print("Drew fig1_scores.png and fig2_runs.png in", folder)
