"""Rebuild E1 and E2 from saved outputs, with no network or access to weights."""
import csv
import io
from collections import defaultdict

from common import (PKG, SIZES, avg, checked_config, ident, load, require, rows,
                    run_dir, save, write)
from data import inputs
from stress import bootstrap, summarize

OUT = PKG / "analysis"
RESOURCES = ("trainable_parameters", "total_parameters", "projection_parameters",
             "generation_parameters", "model_weight_bytes", "generation_weight_bytes",
             "training_wall_seconds", "development_seconds", "training_peak_gpu_bytes",
             "generation_wall_seconds", "generation_peak_gpu_bytes", "seconds_per_example",
             "generated_tokens_per_second")
COLORS = dict(small="#1C66A5", base="#A64326")


def csv_text(records):
    buf = io.StringIO()
    table = csv.DictWriter(buf, fieldnames=list(records[0]), lineterminator="\n")
    table.writeheader()
    table.writerows(records)
    return buf.getvalue()


def rank(reps):
    return sorted(reps, key=lambda x: (-x["representation_gap"], x["dialogue_id"]))


def interval_row(label, result):
    row = dict(comparison=label)
    for col in ("gap", "preference"):
        row[col] = result[col]["mean"]
        row[col + "_lo95"], row[col + "_hi95"] = result[col]["ci95"]
    return row


def diagnostics(size, log, reps, pairs):
    """Distinguish signs of dialogue means, individual wins and ceiling effects."""
    pred = rows(run_dir(size) / "predictions.jsonl")
    return dict(model=size, n_dialogues=len(reps), n_pairs=len(pairs),
                wins=sum(p["preference"] == 1 for p in pairs),
                ties=sum(p["preference"] == .5 for p in pairs),
                losses=sum(p["preference"] == 0 for p in pairs),
                mean_pp=avg(r["positive_positive"] for r in reps),
                mean_pn=avg(r["positive_negative"] for r in reps),
                mean_representation_gap=avg(r["representation_gap"] for r in reps),
                positive_cosine_gaps=sum(r["representation_gap"] > 0 for r in reps),
                positive_mean_likelihood_gaps=sum(r["mean_likelihood_gap"] > 0 for r in reps),
                same_sign=sum(r["representation_gap"] * r["mean_likelihood_gap"] > 0 for r in reps),
                ce_first20=avg(x["ce"] for x in log[:20]), ce_last20=avg(x["ce"] for x in log[-20:]),
                mean_contrast=avg(x["contrast"] for x in log),
                mean_generated_tokens=avg(p["generated_tokens"] for p in pred),
                at_token_limit=sum(p["generated_tokens"] == 128 for p in pred))


def tables():
    e1, e2, bins, reps, logs, summaries = [], [], [], {}, {}, {}
    pairs = {}
    for size in SIZES:
        cfg = checked_config(size)
        root = run_dir(size)
        metrics = load(root / "metrics.json")
        require(metrics["run_id"] == cfg["run_id"] and metrics["status"] == "complete"
                and metrics["n_test"] == 819, f"Finish scoring {size} before analysis")
        res = metrics["resources"]
        e1.append(dict(model=size, run_id=cfg["run_id"], selected_update=cfg["selected_update"],
                       dev_alignscore=cfg["best_dev_alignscore"], n_test=metrics["n_test"],
                       **metrics["quality"], **{k: res[k] for k in RESOURCES},
                       truncated_sources=sum(p["source_truncated"] for p in rows(root / "predictions.jsonl"))))
        logs[size] = rows(root / "training_log.jsonl")
        pairs[size] = rows(root / "stress_scores.jsonl")
        reps[size] = rows(root / "representations.jsonl")
        require(len(pairs[size]) == 60 and len(reps[size]) == 20 and len(logs[size]) == 300,
                f"Incomplete inputs for {size}")
        s = summaries[size] = {**ident(size), **summarize(pairs[size])}
        e2.append(interval_row(size, s["bootstrap"]))
        for key, values in s["edit_bins"].items():
            bins.append(dict(model=size, edit_bin=key, **values))
    paired = bootstrap(pairs["base"], subtract=pairs["small"])
    e2.append(interval_row("base_minus_small", paired))
    for s in summaries.values():
        s["base_minus_small"] = paired
    records = {"e1.csv": e1, "e2.csv": e2, "edit_bins.csv": bins,
               "diagnostics.csv": [diagnostics(k, logs[k], reps[k], pairs[k]) for k in SIZES],
               "representation.csv": reps["small"] + reps["base"]}
    return records, summaries, logs, reps, pairs


def write_figure(fig, name):
    fig.savefig(OUT / (name + ".png"), dpi=200, facecolor="white")
    fig.savefig(OUT / (name + ".pdf"), metadata={"CreationDate": None, "ModDate": None},
                facecolor="white")


def figures(logs, reps):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.ticker import MaxNLocator, ScalarFormatter

    plt.rcParams.update({"font.size": 9, "text.color": "#142F40", "axes.labelcolor": "#142F40",
                         "axes.edgecolor": "#A1B2BA", "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.axisbelow": True,
                         "xtick.color": "#334F61", "ytick.color": "#334F61", "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.25), layout="constrained")
    for ax, col, title in zip(axes, ["ce", "contrast"], ["Token cross-entropy", "PairContrast loss"]):
        ax.grid(axis="y", color="#E5EBEF")
        ax.set_title(title, pad=10)
        ax.set_xlabel("Optimizer update")
        ax.set_xlim(0, 300)
        ax.set_xticks(range(0, 301, 50))
        ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.yaxis.set_major_formatter(ScalarFormatter(useOffset=False))
        for size in SIZES:
            series = [r[col] for r in logs[size]]
            smoothed = np.convolve(series, np.ones(20) / 20, mode="valid")
            ax.plot(range(20, 301), smoothed, label=size.title(), color=COLORS[size],
                    ls="-" if size == "small" else "--", lw=1.65)
    axes[0].legend(frameon=False, loc="best")
    axes[1].axhline(np.log(5), lw=1, c="#42515A", ls=":", label="Equal similarities (ln 5)")
    axes[1].legend(frameon=False, loc="best", fontsize=8)
    fig.supxlabel("Each point averages the current update and the preceding 19 updates.", fontsize=8)
    write_figure(fig, "loss_curves")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.65), sharey=True, layout="constrained")
    for ax, size in zip(axes, SIZES):
        ordered = rank(reps[size])
        ax.set_title("FLAN-T5-" + size, pad=8)
        ax.axhline(0, color="#758A96", lw=.9, ls="--")
        ax.axvline(0, color="#758A96", lw=.9, ls="--")
        ax.grid(axis="y", color="#EDF1F3")
        ax.set_xlabel("Mean cosine difference")
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.ticklabel_format(axis="x", style="sci", scilimits=(-3, 3), useMathText=True)
        for i, row in enumerate(ordered, 1):
            x, y = row["representation_gap"], row["mean_likelihood_gap"]
            ax.scatter(x, y, s=144 if i <= 3 else 37, color=COLORS[size],
                       edgecolor="white", linewidths=.7, alpha=1 if i <= 3 else .65,
                       zorder=3 if i <= 3 else 2)
            if i <= 3:
                ax.text(x, y, str(i), ha="center", va="center", color="white",
                        fontsize=7, weight="bold", zorder=4)
        ax.margins(x=.12, y=.1)
    axes[0].set_ylabel("Mean likelihood gap (nats per token)")
    fig.supxlabel("Each point is one dialogue. Numbers mark the three largest cosine differences in each panel.",
                  fontsize=8)
    write_figure(fig, "representation")
    plt.close(fig)


def example_text(reps, pairs):
    source = {r["id"]: r for r in inputs()["stress"]}
    notes_file = OUT / "interpretations.json"
    notes = load(notes_file) if notes_file.exists() else {}
    selected = defaultdict(list)
    for size in SIZES:
        for i, rep in enumerate(rank(reps[size])[:3], 1):
            selected[rep["dialogue_id"]].append(f"{size} #{i}")
    lines = ["# Reading the largest representation gaps", "",
             "Ranks refer to the numbered points in each panel of the representation figure. "
             "The same dialogue can rank highly for both models. All three original pairs are shown "
             "in source order. The gap is positive minus negative in nats per target token. "
             "Positive and negative are the teacher's labels. The model was given these candidates. "
             "Whitespace is condensed only for display. Scoring uses the complete original texts.", ""]
    for key, ranked in selected.items():
        row = source[key]
        lines.extend(["## " + " and ".join(ranked), "", f"Dialogue ID `{key}`", "",
                      "~~~text", "\n".join(s.rstrip() for s in row["dialogue"].splitlines()), "~~~", "",
                      "| Model | Cosine difference | Mean likelihood gap | Positive / tie / negative |",
                      "| --- | ---: | ---: | ---: |"])
        scores = {}
        for size in SIZES:
            rep = next(x for x in reps[size] if x["dialogue_id"] == key)
            score = scores[size] = [x for x in pairs[size] if x["dialogue_id"] == key]
            counts = [sum(x["preference"] == target for x in score) for target in (1, .5, 0)]
            lines.append(f'| {size} | {rep["representation_gap"]:+.6g} | '
                         f'{rep["mean_likelihood_gap"]:+.5f} | {counts[0]} / {counts[1]} / {counts[2]} |')
        for idx in range(3):
            lines.extend(["", f'**Pair {idx}**  ·  small {scores["small"][idx]["gap"]:+.5f}  ·  '
                          f'base {scores["base"][idx]["gap"]:+.5f}', "",
                          "- Teacher positive — " + " ".join(row["pos"][idx].split()),
                          "- Teacher negative — " + " ".join(row["neg"][idx].split())])
        lines.extend(["", notes.get(key, "This selection needs a fresh reading of the source and scores."), ""])
    return "\n".join(lines)


def analyze():
    records, summaries, logs, reps, pairs = tables()
    for name, table in records.items():
        write(OUT / name, csv_text(table))
    for size in SIZES:
        save(run_dir(size) / "stress_summary.json", summaries[size])
    write(OUT / "examples.md", example_text(reps, pairs))
    figures(logs, reps)
    return {"tables": {k: len(v) for k, v in records.items()},
            "base_minus_small": summaries["base"]["base_minus_small"]}
