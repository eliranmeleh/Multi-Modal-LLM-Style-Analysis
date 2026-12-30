"""Build the A0 poster, ``poster/Poster_Phase_B.pptx`` and ``.pdf`` (80 x 120 cm).

From the root of the repository: ``python docs/poster/build.py``. It needs the
``poster`` extra (``pip install -e ".[poster]"``) and, for the PDF, Microsoft PowerPoint. The chart is drawn from the committed run
directory; every other number is in ``docs/RESULTS.md`` under the finding named beside it here.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import yaml
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Cm, Pt

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "poster" / "Poster_Phase_B.pptx"
RECORD = ROOT / "runs" / "20261216T1757-ff6f0132-s20260731-full"  # F-21
NAVY, INK, MUTED, PALE = "1F3A6E", "191919", "595959", "F2F5FA"
SUSPICIOUS, AUTHENTIC = "C8500F", "1F66BC"
MODEL_FILL, OWN_FILL = "FDEBE1", "E6F0FC"
COLOURS = {"o": SUSPICIOUS, "b": AUTHENTIC, "n": NAVY, "m": MUTED}
LEFT, RIGHT, WIDTH, HALF = 3.0, 41.0, 74.0, 36.0  # the two columns, in cm


def colour(code: str) -> RGBColor:
    """A colour from its six hexadecimal digits."""
    return RGBColor.from_string(code)


def write(
    frame: Any,
    lines: list[str],
    size: float,
    ink: str = INK,
    align: Any = PP_ALIGN.LEFT,
    after: float = 0.35,
) -> None:
    """Fill a text frame. ``**bold**``; ``{o:text}`` is text in a colour of ``COLOURS``; ``- `` a bullet."""
    frame.word_wrap = True
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment, paragraph.space_after = align, Pt(size * after)
        if line.startswith("- "):
            line, properties = line[2:], paragraph._p.get_or_add_pPr()
            indent = int(Pt(size * 0.9))
            properties.set("marL", str(indent))
            properties.set("indent", str(-indent))
            bullet = properties.makeelement(qn("a:buChar"), {"char": "•"})
            properties.append(bullet)
        for part in re.split(r"(\*\*.+?\*\*|\{\w:.+?\})", line):
            if not part:
                continue
            run = paragraph.add_run()
            shade, bold = ink, part.startswith("**")
            if bold:
                part = part[2:-2]
            elif re.fullmatch(r"\{\w:.+\}", part):
                shade, part, bold = COLOURS[part[1]], part[3:-1], True
            run.text = part
            run.font.size, run.font.bold, run.font.name = Pt(size), bold, "Calibri"
            run.font.color.rgb = colour(shade)


def text(
    slide: Any, at: tuple[float, float, float, float], lines: list[str], size: float, **look: Any
) -> Any:
    """A text box at (left, top, width, height), in cm."""
    box = slide.shapes.add_textbox(*(Cm(value) for value in at))
    frame = box.text_frame
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    write(frame, lines, size, **look)
    return box


def block(
    slide: Any, at: tuple[float, float, float, float], fill: str, edge: str | None = None
) -> Any:
    """A plain rectangle, with an edge when one is given."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *(Cm(value) for value in at))
    shape.shadow.inherit = False
    shape.fill.solid()
    shape.fill.fore_color.rgb = colour(fill)
    if edge:
        shape.line.color.rgb, shape.line.width = colour(edge), Pt(3)
    else:
        shape.line.fill.background()
    return shape


def heading(slide: Any, left: float, top: float, width: float, title: str) -> None:
    """A section heading over a thin rule."""
    text(slide, (left, top, width, 2.0), [f"**{title}**"], 44, ink=NAVY)
    block(slide, (left, top + 2.05, width, 0.1), NAVY)


def draw_scores(target: Path) -> None:
    """All 49 scores, sorted, with the threshold: the result of the run of record."""
    with (RECORD / "scores.csv").open(encoding="utf-8", newline="") as handle:
        rows = sorted(csv.DictReader(handle), key=lambda row: float(row["score_mean"]))
    tau = json.loads((RECORD / "threshold.json").read_text(encoding="utf-8"))["tau"]
    cases = yaml.safe_load((ROOT / "data" / "consensus_cases.yaml").read_text(encoding="utf-8"))
    shared = {case["id"] for case in cases["cases"]}
    sources = yaml.safe_load((ROOT / "data" / "corpus_sources.yaml").read_text(encoding="utf-8"))
    entries = next(
        value for value in sources.values() if isinstance(value, list) and len(value) == 49
    )
    apocryphal = {entry["id"] for entry in entries if entry.get("apocryphal")}

    plt.rcParams.update({"font.family": "Calibri", "font.size": 17})
    figure, axes = plt.subplots(figsize=(36 / 2.54, 40.6 / 2.54))
    figure.subplots_adjust(left=0.325, right=0.985, top=0.99, bottom=0.07)
    axes.axvspan(tau, 0.1, color="#fdf3ec", zorder=0)
    axes.axvline(tau, color=f"#{INK}", lw=2.2, zorder=1)
    for height, row in enumerate(rows):
        score, flagged = float(row["score_mean"]), row["label"] == "suspicious"
        shade = f"#{SUSPICIOUS if flagged else AUTHENTIC}"
        kind = row["creation_id"]
        marker = "D" if kind in apocryphal else "s" if kind in shared else "o"
        axes.plot([0, score], [height, height], color=shade, lw=1.6, alpha=0.35, zorder=2)
        look = {"mfc": shade if flagged else "white", "mec": shade, "mew": 2.4, "ls": ""}
        axes.plot(score, height, marker, ms=11, zorder=3, **look)
        axes.text(
            -0.0015,
            height,
            row["title"].split(", Prince")[0],
            ha="right",
            va="center",
            size=20 if flagged or kind in shared else 18,
            weight="bold" if flagged or kind in shared else "normal",
            color=shade if flagged else f"#{INK}",
        )
    axes.text(tau + 0.0012, 3.4, "suspicious", color=f"#{SUSPICIOUS}", size=24, weight="bold")
    axes.text(
        tau - 0.0012, 3.4, "authentic", color=f"#{AUTHENTIC}", size=24, weight="bold", ha="right"
    )
    axes.text(tau + 0.0012, 1.4, f"threshold {tau:.4f}", color=f"#{INK}", size=19)
    kinds = (("D", "listed as apocryphal"), ("s", "known co-author"), ("o", "all other works"))
    for marker, label in kinds:
        axes.plot([], [], marker, ms=11, mfc="white", mec=f"#{INK}", mew=2, ls="", label=label)
    axes.legend(
        loc="lower left", bbox_to_anchor=(tau / 0.092 - 0.012, 0.125), fontsize=20, frameon=False
    )
    axes.set(xlim=(0, 0.092), ylim=(-0.8, 48.8), yticks=[])
    axes.set_xticks([0, 0.02, 0.04, 0.06, 0.08], ["0", "0.02", "0.04", "0.06", "0.08"], size=20)
    axes.set_xlabel(
        "score: mean share of function words changed, added or removed", size=22, color=f"#{INK}"
    )
    axes.tick_params(length=0)
    for spine in axes.spines.values():
        spine.set_visible(False)
    figure.savefig(target, dpi=300, facecolor="white")
    plt.close(figure)


def add_header(slide: Any) -> None:
    """The names, as the course asks: title, code, students, supervisors and logo."""
    block(slide, (0, 0, 80, 17), NAVY)
    block(slide, (62.5, 2.2, 14.5, 7.0), "FFFFFF")
    logo = slide.shapes.add_picture(
        str(ROOT / "docs" / "book" / "figures" / "braude_logo.png"),
        Cm(63.2),
        Cm(2.9),
        width=Cm(13.1),
    )
    if logo.height > Cm(5.6):
        logo.width, logo.height = int(logo.width * Cm(5.6) / logo.height), Cm(5.6)
    logo.left = Cm(62.5) + (Cm(14.5) - logo.width) // 2
    logo.top = Cm(2.2) + (Cm(7.0) - logo.height) // 2
    text(
        slide,
        (LEFT, 1.9, 58, 2),
        ["Capstone Project Phase B   |   Project 26-2-R-6"],
        34,
        ink="FFFFFF",
    )
    text(slide, (LEFT, 3.7, 58, 4.4), ["**Multi-Modal LLM Style Analysis**"], 100, ink="FFFFFF")
    subtitle = "Detecting misattributed creations in the Shakespeare corpus through LLM-based style normalization"
    text(slide, (LEFT, 8.3, 58, 3), [subtitle], 34, ink="FFFFFF")
    people = [
        ("Students", "**Eliran Melihov, Miron Hanukaiev**"),
        ("Supervisors", "**Dr. Renata Avros, Prof. Zeev Volkovich**"),
    ]
    for left, (role, names) in zip((LEFT, 33.0), people, strict=True):
        text(slide, (left, 12.3, 34, 3.4), [role, names], 32, ink="FFFFFF", after=0.05)
    college = ["Braude College of Engineering", "Software Engineering Department"]
    text(slide, (56.5, 10.0, 20.5, 2.4), college, 24, ink="FFFFFF", align=PP_ALIGN.RIGHT, after=0)


def add_question(slide: Any, top: float) -> None:
    """The background and the question, then the idea in one sentence of text."""
    heading(slide, LEFT, top, HALF, "The question")
    lines = [
        "**Can a language model find the works by another hand in a corpus that carries one author's "
        "name, without training and without texts by other authors to compare with?**",
        "- Scholars have doubted for over a century that every work under Shakespeare's name is his alone.",
        "- Earlier methods train classifiers on other authors, and their scores are hard to explain.",
        "- Our corpus: the 49 works studied by Volkovich and Avros (2025), about 1,056,000 words.",
    ]
    text(slide, (LEFT, top + 2.8, HALF, 16.0), lines, 32)

    heading(slide, RIGHT, top, HALF, "The idea in one sentence of text")
    block(slide, (RIGHT, top + 2.9, HALF, 9.3), PALE)
    inner = HALF - 2
    lines = [
        "{m:Original}",
        "{b:Do} {b:you} know {b:what} {b:he} {b:does} when {b:the} night comes?",
        "{m:Rewritten in the style of the corpus}",
        "{o:Dost} {o:thou} know {b:what} {b:he} {o:doth} when {b:the} night comes?",
    ]
    text(slide, (RIGHT + 1, top + 3.5, inner, 8.5), lines, 34)
    lines = [
        "3 of the 6 function words (in colour) changed, so the distance is **3 / 6 = 0.5**. "
        "A text already in the shared style changes little. A text by another hand should change more."
    ]
    text(slide, (RIGHT, top + 12.9, HALF, 5.9), lines, 32)


def add_method(slide: Any, top: float) -> None:
    """The six steps, left to right."""
    heading(slide, LEFT, top, WIDTH, "The method: six steps, repeated for several runs")
    steps = [
        (
            "1  Profile",
            "The model reads the corpus, without the author's name or the titles, and describes the shared style.",
            True,
        ),
        ("2  Chunk", "Every work is cut into chunks of 400 words.", False),
        (
            "3  Rewrite",
            "The model rewrites each chunk to match the profile and keeps its content.",
            True,
        ),
        (
            "4  Distance",
            "The share of function words changed, added or removed to turn the chunk into its rewrite.",
            False,
        ),
        ("5  Average", "Over the chunks of a work, then over the runs.", False),
        (
            "6  Threshold",
            "Otsu's method splits the 49 scores into authentic and suspicious.",
            False,
        ),
    ]
    gap = 1.6
    width = (WIDTH - 5 * gap) / 6
    for index, (title, words, model) in enumerate(steps):
        left = LEFT + index * (width + gap)
        fill, edge = (MODEL_FILL, SUSPICIOUS) if model else (OWN_FILL, AUTHENTIC)
        block(slide, (left, top + 3.0, width, 10.2), fill, edge)
        text(slide, (left + 0.5, top + 3.5, width - 1, 1.8), [f"**{title}**"], 34)
        text(slide, (left + 0.5, top + 5.4, width - 1, 7.6), [words], 28)
        if index:
            line = slide.shapes.add_connector(
                MSO_CONNECTOR.STRAIGHT,
                Cm(left - gap + 0.1),
                Cm(top + 8.1),
                Cm(left - 0.1),
                Cm(top + 8.1),
            )
            line.line.color.rgb, line.line.width = colour(MUTED), Pt(5)
            end = line.line._get_or_add_ln()
            end.append(end.makeelement(qn("a:tailEnd"), {"type": "triangle"}))
    note = (
        "{o:Orange}: calls the language model.  {b:Blue}: our own code, always the same result.  "
        "Runs 2 and 3 each add one foreign work to the corpus, to test how stable the labels are."
    )
    text(slide, (LEFT, top + 13.8, WIDTH, 1.6), [note], 27)


def add_metrics(slide: Any, left: float, top: float) -> None:
    """The metrics fixed in Book A and whether each was met (F-21, F-06, F-22, F-08, F-27, F-07)."""
    heading(slide, left, top, HALF, "Did we meet our metrics?")
    groups = [
        ("Success metrics", [
            ("Labels are stable across the runs", "0 of 30 judged works changed label *", True),
            ("The profile matters, not only the model's memory", "0.029 with it, 0.075 without; p\u00a0<\u00a00.001", True),
            ("Known co-written plays are found", "1 of 5, needed 4", False),
        ]),
        ("Validation checks", [
            ("The model repeats itself", "99 of 100 chunks, needed 90", True),
            ("Labels hold without the added foreign works", "0 of 34 works changed", True),
            ("Works kept out of the profile are labelled correctly", "6 of 8, needed 8", False),
            ("A foreign passage inside a work is noticed", "0 of 3 works", False),
        ]),
    ]  # fmt: skip
    line, height = top + 2.5, 2.6
    for title, rows in groups:
        text(slide, (left, line + 0.2, HALF, 1.4), [f"**{title}**"], 28, ink=MUTED)
        line += 1.6
        for index, (name, result, met) in enumerate(rows):
            if index % 2 == 0:
                block(slide, (left, line, HALF, height), PALE)
            for start, width, words in (
                (0.4, 17.6, name),
                (18.6, 11.2, result),
                (30.6, 5.2, "{b:Met}" if met else "{o:Not met}"),
            ):
                box = text(slide, (left + start, line, width, height), [words], 27, after=0)
                box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            line += height
    note = (
        "* In 20 more runs with chunks of 800 words, 1 of 19 changed, a short poem: not met there."
    )
    text(slide, (left, line + 0.3, HALF, 1.3), [note], 24, ink=MUTED)


def add_challenges(slide: Any, left: float, top: float) -> None:
    """The three challenges that shaped the work (F-15 and F-16, F-15 and F-19, F-25 to F-28)."""
    heading(slide, left, top, HALF, "Challenges, and what we did about them")
    lines = [
        "- **The first profile described one play only.** We now profile small groups of works, keep what "
        "they share, and stop a run whose profile quotes a single work.",
        "- **The model's answers change over time.** We store every answer, so the reported scores can be "
        "reproduced byte for byte, with no key and no cost.",
        "- **A score can rise for reasons that are not style:** old spelling, a scene in French, a moved "
        "passage. We found them by reading the texts and their rewrites. None of them changes the nine.",
    ]
    text(slide, (left, top + 2.8, HALF, 19.0), lines, 31)


def add_conclusions(slide: Any, top: float) -> None:
    """What we conclude, the tools, and the way to the repository."""
    block(slide, (0, top, 80, 120 - top), PALE)
    heading(slide, LEFT, top + 1.2, 44, "Conclusions")
    lines = [
        '- **Most whole works by other hands rank high, but not all.** "Authentic" does not prove that '
        "Shakespeare wrote the text.",
        "- **A co-author's share inside a play is not found.**",
        "- **Read the result as a ranking with a clear top group.** 20 more runs with chunks of 800 words "
        "keep the same nine and add three works at the edge.",
    ]
    text(slide, (LEFT, top + 3.9, 44, 11.5), lines, 30)
    heading(slide, 50, top + 1.2, 15.5, "Tools")
    lines = [
        "Python 3.11, Google Colab",
        "Gemini 3.1 Flash-Lite",
        "NumPy, SciPy, scikit-learn",
        "pytest, GitHub Actions",
        "Main run: 8,179 model calls, $11.29",
    ]
    text(slide, (50, top + 3.9, 15.5, 11), lines, 28)
    code = str(Path(__file__).resolve().parent / "qr_repository.png")
    slide.shapes.add_picture(code, Cm(67.5), Cm(top + 1.4), width=Cm(9.5))
    text(
        slide,
        (66.5, top + 11.1, 11.5, 2.6),
        ["Code, books, data", "and recorded runs"],
        24,
        align=PP_ALIGN.CENTER,
        after=0,
    )


def build(target: Path) -> None:
    """Put the parts on one slide of 80 x 120 cm."""
    deck = Presentation()
    deck.slide_width, deck.slide_height = Cm(80), Cm(120)
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    add_header(slide)
    add_question(slide, 18.6)
    add_method(slide, 38.2)
    heading(slide, LEFT, 55.0, HALF, "Nine of the 49 works stand out")
    line = (
        "Six are apocryphal plays, two were written with John Fletcher (The Two Noble Kinsmen, also listed "
        "as apocryphal, and King Henry VIII), and one is The Merry Wives of Windsor."
    )
    text(slide, (LEFT, 57.8, HALF, 4.6), [line], 31)
    with tempfile.TemporaryDirectory() as work:
        chart = Path(work) / "scores.png"
        draw_scores(chart)
        slide.shapes.add_picture(str(chart), Cm(LEFT), Cm(62.4), width=Cm(HALF))
    add_metrics(slide, RIGHT, 55.0)
    add_challenges(slide, RIGHT, 82.6)
    add_conclusions(slide, 104.0)
    deck.core_properties.title = "Multi-Modal LLM Style Analysis"
    deck.core_properties.author = "Eliran Melihov, Miron Hanukaiev"
    deck.core_properties.last_modified_by = "Eliran Melihov"
    deck.save(str(target))


def export(target: Path) -> bool:
    """Let PowerPoint write the PDF and name every text that is taller than its box."""
    try:
        import win32com.client
    except ImportError:
        return False
    program = win32com.client.DispatchEx("PowerPoint.Application")
    deck = program.Presentations.Open(str(target), WithWindow=False)
    try:
        for shape in deck.Slides(1).Shapes:
            if shape.HasTextFrame and shape.TextFrame.HasText:
                spare = shape.Height - shape.TextFrame.TextRange.BoundHeight
                if spare < 0:
                    words = shape.TextFrame.TextRange.Text[:50]
                    print(f"  {-spare / 28.35:.1f} cm too tall: {words!r}")
        deck.SaveAs(str(target.with_suffix(".pdf")), 32)
    finally:
        deck.Close()
        if program.Presentations.Count == 0:
            program.Quit()
    return True


if __name__ == "__main__":
    file = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else TARGET
    file.parent.mkdir(parents=True, exist_ok=True)
    build(file)
    print(f"Wrote {file.name}", "and its PDF" if export(file) else "only: PowerPoint makes the PDF")
