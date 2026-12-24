"""Figures.

The score figure is not decoration. The book makes it a validation step: `tau` must fall in a
visible gap, and agreement between the automatic threshold and that visible gap is the evidence that
the two-cluster structure is real. The figure is how a reader checks the claim without rerunning
anything, so every creation is named on its own row: a reader must be able to point at a dot and say
which creation it is.

Three figures, drawn from the same table as ``scores.csv``:

* ``sorted_scatter.png``: every creation's score, highest first, with the range across the runs,
  `tau` and the borderline band;
* ``histogram.png``: how the scores are spread, split at `tau`, with the bimodality check in words;
* ``run_variance.png``: every creation's score in each of the `M` runs, in the same row order.

A run directory is immutable (R9), so :func:`run_figures` redraws the figures of a finished run from
its ``scores.csv`` and ``threshold.json`` into another directory. It makes no model call.
"""

from __future__ import annotations

import json
import math
import re
import textwrap
from collections.abc import Collection, Sequence
from pathlib import Path
from typing import Any, Literal

import matplotlib

matplotlib.use("Agg")  # no display in CI or on a headless run

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

from mmlsa.pipeline.classify import AUTHENTIC, SUSPICIOUS, ThresholdResult

AUTHENTIC_COLOUR = "#257de0"
SUSPICIOUS_COLOUR = "#f47230"
INK = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"
BAND = "#ececec"
RANGE_ALPHA = 0.45
LABEL_COLOURS = {AUTHENTIC: AUTHENTIC_COLOUR, SUSPICIOUS: SUSPICIOUS_COLOUR}
RUN_MARKERS = ("o", "^", "s", "D", "v", "P", "X", "*")

ROW_HEIGHT = 0.27  # inches per creation: enough for a 9-point title with no overlap
MARGIN_HEIGHT = 2.3  # inches for the title, the axis and the notes
FIGURE_WIDTH = 9.5
DPI = 150

SCORE_LABEL = (
    "score: mean style distance of the creation's rewritten passages "
    "(higher = further from the corpus style)"
)
RUN_COLUMN = re.compile(r"^s_(\d+)$")


def sorted_scatter(
    frame: pd.DataFrame,
    threshold: ThresholdResult,
    path: Path,
    *,
    borderline_band: float | None = None,
    highlight: Collection[str] = (),
    highlight_label: str = "highlighted creation",
    title: str = "Score of every creation, highest first",
) -> Path:
    """Every creation on its own row, named, with its mean score, its range across the runs and `tau`.

    ``frame`` has the columns of ``scores.csv``: ``creation_id``, ``title``, ``score_mean``,
    ``label`` and one ``s_<i>`` per run. Rows without a score are left out. ``highlight`` names
    creations to draw as diamonds with a bold name, such as the consensus cases of the report.
    """
    rows = _prepared(frame)
    runs = _run_columns(rows)
    count = len(rows)
    positions = np.arange(count)[::-1]  # the highest score on the top row
    chosen = rows["creation_id"].isin(set(highlight)).to_numpy()

    figure, axes = _rows_figure(count)
    if borderline_band:
        axes.axvspan(
            threshold.tau - borderline_band, threshold.tau + borderline_band, color=BAND, zorder=0
        )
    _threshold_line(axes, threshold.tau)

    for label, colour in LABEL_COLOURS.items():
        mine = (rows["label"] == label).to_numpy()
        if len(runs) >= 2:
            per_run = rows.loc[mine, runs].to_numpy(dtype=float)
            axes.hlines(
                positions[mine],
                np.nanmin(per_run, axis=1),
                np.nanmax(per_run, axis=1),
                color=colour,
                linewidth=2,
                alpha=RANGE_ALPHA,
                zorder=2,
            )
        for diamond in (False, True):
            these = mine & (chosen == diamond)
            axes.scatter(
                rows.loc[these, "score_mean"],
                positions[these],
                s=64 if diamond else 46,
                marker="D" if diamond else "o",
                color=colour,
                edgecolor=INK if diamond else "white",
                linewidth=1.1,
                zorder=3,
            )

    _name_rows(axes, rows, positions, chosen)
    axes.set_xlabel(SCORE_LABEL, color=MUTED, fontsize=9)
    axes.set_title(title, loc="left", fontsize=12, color=INK, pad=24)

    handles: list[Any] = [
        _dot(SUSPICIOUS_COLOUR, f"suspicious: score above \u03c4 ({_count(rows, SUSPICIOUS)})"),
        _dot(AUTHENTIC_COLOUR, f"authentic ({_count(rows, AUTHENTIC)})"),
    ]
    if chosen.any():
        handles.append(
            Line2D(
                [], [], marker="D", ls="", color="white", markeredgecolor=INK, label=highlight_label
            )
        )
    if len(runs) >= 2:
        handles.append(
            Line2D([], [], color=MUTED, lw=2, alpha=0.6, label=f"range across the {len(runs)} runs")
        )
    handles.append(_tau_handle(threshold))
    if borderline_band:
        handles.append(
            Patch(color=BAND, label=f"borderline band, \u03c4 \u00b1 {borderline_band:g}")
        )
    _legend(axes, handles)
    _flag_note(axes, threshold)
    return _save(figure, path)


def histogram(
    scores: Sequence[float],
    threshold: ThresholdResult,
    path: Path,
    *,
    bins: int = 20,
    title: str = "How the scores are spread",
) -> Path:
    """The histogram the book asks to inspect when the distribution may not be bimodal.

    The bins are laid so that `tau` falls on a bin edge, so every bar lies wholly on one side of it
    and takes that side's colour. The bimodality diagnostics are written out under the plot.
    """
    values = np.asarray([v for v in scores if v is not None and not math.isnan(v)], dtype=float)
    tau = threshold.tau
    width = (values.max() - values.min()) / bins if values.max() > values.min() else 1e-3
    low = math.floor((values.min() - tau) / width)
    high = math.ceil((values.max() - tau) / width)
    edges = tau + np.arange(low, max(high, low + 1) + 1) * width

    figure, axes = plt.subplots(figsize=(FIGURE_WIDTH, 5.2))
    below, above = values[values <= tau], values[values > tau]
    for part, colour in ((below, AUTHENTIC_COLOUR), (above, SUSPICIOUS_COLOUR)):
        if len(part):
            axes.hist(part, bins=edges.tolist(), color=colour, rwidth=0.9, zorder=2)
    _threshold_line(axes, tau)

    axes.yaxis.set_major_locator(MaxNLocator(integer=True))
    axes.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    axes.set_axisbelow(True)
    axes.set_ylabel("number of creations", color=MUTED, fontsize=9)
    axes.set_xlabel(SCORE_LABEL, color=MUTED, fontsize=9)
    axes.set_title(title, loc="left", fontsize=12, color=INK, pad=24)
    _plain_axes(axes)
    _legend(
        axes,
        [
            Patch(
                color=AUTHENTIC_COLOUR, label=f"authentic: score at or below \u03c4 ({len(below)})"
            ),
            Patch(color=SUSPICIOUS_COLOUR, label=f"suspicious: score above \u03c4 ({len(above)})"),
            _tau_handle(threshold),
        ],
        loc="upper right",
    )

    diagnostics = threshold.diagnostics
    separability = diagnostics.get("separability")
    gap_ratio = diagnostics.get("gap_ratio")
    if separability is not None and gap_ratio is not None:
        verdict = (
            "The check raised a flag: " + "; ".join(diagnostics["flags"]) + "."
            if threshold.flagged
            else "The check raised no flag: \u03c4 falls in a visible gap."
        )
        _note(
            axes,
            f"Bimodality check. Separability {separability:.2f}: the share of the scores' variance "
            f"that the split into two groups explains (1 = two perfectly separate groups). Gap at "
            f"\u03c4 {gap_ratio:.2f} SD: the empty space between the two groups, in standard "
            f"deviations of the scores. {verdict}",
        )
    return _save(figure, path)


def run_variance(
    frame: pd.DataFrame,
    path: Path,
    *,
    tau: float | None = None,
    title: str = "Score of every creation in each run",
) -> Path:
    """Every creation's score in each of the `M` runs, in score order.

    A short line means the runs agree on the creation; a long one means its score moved between
    runs. The rows are in the order of :func:`sorted_scatter`, so the two figures read together.

    Up to ``len(RUN_MARKERS)`` runs each have a marker shape of their own. With more, a shape would
    stand for several runs, so every run gets the same dot and the legend says so.
    """
    rows = _prepared(frame)
    runs = _run_columns(rows)
    count = len(rows)
    positions = np.arange(count)[::-1]
    per_run = rows[runs].to_numpy(dtype=float)
    colours = [LABEL_COLOURS.get(label, INK) for label in rows["label"]]
    told_apart = len(runs) <= len(RUN_MARKERS)
    markers = RUN_MARKERS[: len(runs)] if told_apart else RUN_MARKERS[:1] * len(runs)

    figure, axes = _rows_figure(count)
    if tau is not None:
        _threshold_line(axes, tau)
    axes.hlines(
        positions,
        np.nanmin(per_run, axis=1),
        np.nanmax(per_run, axis=1),
        color=MUTED,
        linewidth=1,
        alpha=0.5,
        zorder=2,
    )
    for index, marker in enumerate(markers):
        axes.scatter(
            per_run[:, index],
            positions,
            s=38 if told_apart else 26,
            marker=marker,
            alpha=1.0 if told_apart else 0.6,
            color=colours,
            edgecolor="white",
            linewidth=0.7,
            zorder=3,
        )

    _name_rows(axes, rows, positions, np.zeros(count, dtype=bool))
    axes.set_xlabel(SCORE_LABEL, color=MUTED, fontsize=9)
    axes.set_title(title, loc="left", fontsize=12, color=INK, pad=24)
    names = (
        [f"run {RUN_COLUMN.match(column).group(1)}" for column in runs]  # type: ignore[union-attr]
        if told_apart
        else [f"one of the {len(runs)} runs"]
    )
    handles: list[Any] = [
        Line2D([], [], marker=marker, ls="", color=MUTED, label=name)
        for marker, name in zip(markers, names, strict=False)
    ]
    handles += [
        Patch(color=SUSPICIOUS_COLOUR, label="suspicious creation"),
        Patch(color=AUTHENTIC_COLOUR, label="authentic creation"),
    ]
    if tau is not None:
        handles.append(Line2D([], [], color=MUTED, ls="--", lw=1.2, label="threshold \u03c4"))
    _legend(axes, handles)
    _note(
        axes,
        "Each marker is the creation's score in one run. A short line means the runs agree; "
        "a long line means the score moved between the runs.",
    )
    return _save(figure, path)


def draw_figures(
    frame: pd.DataFrame,
    threshold: ThresholdResult,
    out_dir: Path,
    *,
    borderline_band: float | None = None,
    highlight: Collection[str] = (),
    highlight_label: str = "highlighted creation",
) -> dict[str, Path]:
    """Draw the three figures of a run into ``out_dir``; returns them by name."""
    scored = _prepared(frame)
    return {
        "scores": sorted_scatter(
            frame,
            threshold,
            out_dir / "sorted_scatter.png",
            borderline_band=borderline_band,
            highlight=highlight,
            highlight_label=highlight_label,
        ),
        "histogram": histogram(scored["score_mean"].tolist(), threshold, out_dir / "histogram.png"),
        "runs": run_variance(frame, out_dir / "run_variance.png", tau=threshold.tau),
    }


def run_figures(
    run_dir: Path,
    out_dir: Path,
    *,
    highlight: Collection[str] = (),
    highlight_label: str = "highlighted creation",
) -> dict[str, Path]:
    """Redraw a finished run's figures from its ``scores.csv`` and ``threshold.json``.

    The run directory is only read (R9). The borderline band comes from the run's own
    ``config.snapshot.yaml``; without it the band is not drawn.
    """
    frame = pd.read_csv(run_dir / "scores.csv")
    recorded = json.loads((run_dir / "threshold.json").read_text(encoding="utf-8"))
    threshold = ThresholdResult(
        tau=float(recorded["tau"]),
        method=str(recorded.get("method", "")),
        between_class_variance=recorded.get("between_class_variance"),
        diagnostics=dict(recorded.get("diagnostics") or {}),
    )
    return draw_figures(
        frame,
        threshold,
        out_dir,
        borderline_band=_borderline_band(run_dir),
        highlight=highlight,
        highlight_label=highlight_label,
    )


def _borderline_band(run_dir: Path) -> float | None:
    """The borderline band the run was classified with, from its configuration snapshot."""
    snapshot = run_dir / "config.snapshot.yaml"
    if not snapshot.is_file():
        return None
    settings = yaml.safe_load(snapshot.read_text(encoding="utf-8")) or {}
    band = (settings.get("classify") or {}).get("borderline_band")
    return float(band) if band is not None else None


def _prepared(frame: pd.DataFrame) -> pd.DataFrame:
    """The scored rows, with numeric scores and a display name, highest score first."""
    rows = frame.copy()
    rows["score_mean"] = pd.to_numeric(rows["score_mean"], errors="coerce")
    for column in _run_columns(rows):
        rows[column] = pd.to_numeric(rows[column], errors="coerce")
    rows = rows[rows["score_mean"].notna()]
    titles = rows["title"].tolist() if "title" in rows.columns else [None] * len(rows)
    rows["name"] = [
        title.strip() if isinstance(title, str) and title.strip() else str(creation_id)
        for title, creation_id in zip(titles, rows["creation_id"], strict=True)
    ]
    rows["label"] = rows["label"].fillna("").astype(str) if "label" in rows else ""
    return rows.sort_values("score_mean", ascending=False, kind="stable").reset_index(drop=True)


def _run_columns(frame: pd.DataFrame) -> list[str]:
    """The per-run score columns, ``s_1`` to ``s_M``, in run order."""
    found = [column for column in frame.columns if RUN_COLUMN.match(str(column))]
    return sorted(found, key=lambda column: int(column.split("_", 1)[1]))


def _rows_figure(count: int) -> tuple[plt.Figure, plt.Axes]:
    """A figure tall enough to give every creation its own readable row."""
    figure, axes = plt.subplots(figsize=(FIGURE_WIDTH, ROW_HEIGHT * count + MARGIN_HEIGHT))
    axes.set_ylim(-0.7, count - 0.3)
    axes.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    axes.set_axisbelow(True)
    _plain_axes(axes)
    axes.spines["left"].set_visible(False)
    axes.tick_params(axis="y", length=0)
    return figure, axes


def _name_rows(axes: plt.Axes, rows: pd.DataFrame, positions: np.ndarray, bold: np.ndarray) -> None:
    """Write each creation's name on its row; highlighted ones in bold."""
    axes.set_yticks(positions)
    axes.set_yticklabels(rows["name"], fontsize=9, color=INK)
    for tick, strong in zip(axes.get_yticklabels(), bold, strict=True):
        if strong:
            tick.set_fontweight("bold")


def _threshold_line(axes: plt.Axes, tau: float) -> None:
    """`tau` as a dashed line, named just above the plot."""
    axes.axvline(tau, color=MUTED, linestyle="--", linewidth=1.2, zorder=1)
    axes.annotate(
        f"\u03c4 = {tau:.4f}",
        xy=(tau, 1.0),
        xycoords=("data", "axes fraction"),
        xytext=(0, 4),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=9,
        color=MUTED,
    )


def _tau_handle(threshold: ThresholdResult) -> Line2D:
    method = f" ({threshold.method.replace('_', ' ')})" if threshold.method else ""
    return Line2D([], [], color=MUTED, ls="--", lw=1.2, label=f"threshold \u03c4{method}")


def _dot(colour: str, label: str) -> Line2D:
    return Line2D(
        [], [], marker="o", ls="", markersize=7, color=colour, markeredgecolor="white", label=label
    )


def _count(rows: pd.DataFrame, label: str) -> int:
    return int((rows["label"] == label).sum())


def _legend(
    axes: plt.Axes,
    handles: Sequence[Any],
    *,
    loc: Literal["lower right", "upper right"] = "lower right",
) -> None:
    legend = axes.legend(
        handles=list(handles), loc=loc, fontsize=9, frameon=True, borderpad=0.8, labelcolor=INK
    )
    legend.get_frame().set_facecolor("white")
    legend.get_frame().set_edgecolor(GRID)
    legend.get_frame().set_alpha(0.95)


def _flag_note(axes: plt.Axes, threshold: ThresholdResult) -> None:
    if threshold.flagged:
        _note(
            axes,
            "The bimodality check raised a flag: "
            + "; ".join(threshold.diagnostics["flags"])
            + ". See the histogram.",
        )


def _note(axes: plt.Axes, text: str) -> None:
    """A wrapped note under the x-axis label."""
    axes.annotate(
        textwrap.fill(text, width=120),
        xy=(0, 0),
        xycoords="axes fraction",
        xytext=(0, -46),
        textcoords="offset points",
        ha="left",
        va="top",
        fontsize=8.5,
        color=MUTED,
        annotation_clip=False,
    )


def _plain_axes(axes: plt.Axes) -> None:
    axes.spines[["top", "right"]].set_visible(False)
    for side in ("left", "bottom"):
        axes.spines[side].set_color(GRID)
    axes.tick_params(colors=MUTED, labelsize=9)


def _save(figure: plt.Figure, path: Path) -> Path:
    """Write a figure and release it, so a long run does not accumulate open figures.

    The ``Software`` text is left out: it names the matplotlib version, so the same picture drawn on
    another machine would be another file.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(
        path,
        dpi=DPI,
        bbox_inches="tight",
        pad_inches=0.25,
        facecolor="white",
        metadata={"Software": None},
    )
    plt.close(figure)
    return path
