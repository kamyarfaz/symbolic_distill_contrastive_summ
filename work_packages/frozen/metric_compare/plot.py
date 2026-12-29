"""Optional compact figure for the shared report, derived from both checked CSVs."""
import argparse
import csv
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from pairs import FROZEN, SIZES, check


def records(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def figure(folder):
    matrix = records(folder / "metric_disagreement.csv")
    rates = {r["comparison"]: r for r in records(folder / "metric_agreement.csv")}
    labels = ("positive", "tie", "negative")
    ink = "#142E41"
    quiet = "#3F5867"
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(7.05, 3.18))
    fig.text(.5, .937, "Frozen model decisions and AlignScore", ha="center",
             va="center", color=ink, weight="bold", size=13)
    fig.text(.5, .854, "60 pairs from 20 dialogues   /   Rows show the model decision, columns show AlignScore",
             ha="center", color=quiet, size=9.2)
    for n, size in enumerate(SIZES):
        x = .015 + n*.50
        ax = fig.add_axes([x, .235, .47, .45])
        ax.set_xlim(-1.2, 3)
        ax.set_ylim(3, -.6)
        ax.axis("off")
        items = [row for row in matrix if row["model"] == size]
        check([r["model_decision"] for r in items] == list(labels), "Unexpected matrix order")
        check(sum(int(r["total"]) for r in items) == 60, "Expected 60 decisions per model")
        matches = sum(int(row[f"alignscore_{labels[i]}"]) for i, row in enumerate(items))
        check(matches == int(rates[size]["matches"]), "Diagonal and agreement disagree")
        fig.text(x+.23, .746, "FLAN-T5-" + size, ha="center", weight="bold", size=11.2, color=ink)
        for i, row in enumerate(items):
            ax.text(i+.5, -.32, labels[i].capitalize(), ha="center", va="center", size=9, color=quiet)
            ax.text(-.10, i+.5, labels[i].capitalize(), ha="right", va="center", size=9, color=quiet)
            for j, label in enumerate(labels):
                count = int(row["alignscore_" + label])
                fill = "#EEF2F4" if count == 0 else "#13665F" if i == j else "#FFE4BE"
                color = "#657984" if count == 0 else "white" if i == j else "#783A0A"
                ax.add_patch(Rectangle((j, i), 1, 1, facecolor=fill, edgecolor="white", linewidth=1.7))
                ax.text(j+.5, i+.5, str(count), ha="center", va="center", size=11.5,
                        color=color, weight="bold" if count else "normal")
        fig.text(x+.23, .157, f"{matches}/60 agree ({matches/60:.1%})", ha="center",
                 weight="bold", color="#10574F", size=10)
    diff = rates["base_minus_small"]
    delta, low, high = [100 * float(diff[k]) for k in ("rate", "ci95_low", "ci95_high")]
    fig.add_artist(Rectangle((.02,.012), .96,.102, transform=fig.transFigure, facecolor="#EDF3F6"))
    fig.text(.50, .062, f"Base minus small   {delta:+.1f} percentage points    ·    95% paired CI  [{low:.1f}, {high:.1f}]",
             ha="center", va="center", color=ink, size=9.5)
    return fig


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--analysis", type=Path, default=FROZEN / "analysis")
    folder = cli.parse_args().analysis
    fig = figure(folder)
    for fmt in ("png", "pdf"):
        path = folder / f"metric_disagreement.{fmt}"
        stream = BytesIO()
        meta = {"CreationDate": None, "ModDate": None} if fmt == "pdf" else {}
        fig.savefig(stream, format=fmt, metadata=meta, dpi=200)
        data = stream.getvalue()
        check(not path.exists() or path.read_bytes() == data, "Different plot exists. Use another directory.")
        if not path.exists():
            path.write_bytes(data)
    plt.close(fig)


if __name__ == "__main__":
    main()
