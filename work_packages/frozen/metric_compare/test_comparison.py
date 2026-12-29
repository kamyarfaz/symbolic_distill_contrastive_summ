"""Small deterministic checks. None of the synthetic rows are experimental outputs."""
from pathlib import Path
import tempfile
import unittest

import numpy as np

from agreement import SIZES, compare, read_likelihood, statistics, table
from pairs import (EPS, FROZEN, HERE, as_json, decision, index, preference, publish,
                   read_json, read_rows, stress_set)


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.ids = [f"{n:02d}" for n in range(20)]
        self.rows = [decision(d, i, 0.8, 0.2) for d in self.ids for i in range(3)]
        self.metric = index(self.rows, self.ids)

    def test_split_from_hashed_files(self):
        records = stress_set()
        self.assertEqual(len(records), 20)
        self.assertEqual(list(records), sorted(records))
        self.assertEqual(sum(len(v["summaries"]) for v in records.values()), 60)

    def test_tie_includes_both_boundaries(self):
        self.assertEqual([preference(g) for g in [-2*EPS, -EPS, 0, EPS, 2*EPS]], [0, .5, .5, .5, 1])

    def test_duplicate_missing_miskeyed(self):
        for replacement in [self.rows[0], dict(self.rows[-1], dialogue_id="outside"),
                            dict(self.rows[-1], pair_index=3), dict(self.rows[-1], pair_index=True)]:
            with self.assertRaises(ValueError):
                index(self.rows[:-1] + [replacement], self.ids)
        with self.assertRaises(ValueError):
            index(self.rows[:-1], self.ids)

    def test_invalid_score_preference_or_gap(self):
        for changes in [dict(positive_score=float("nan")), dict(negative_score=-.2),
                        dict(gap=.4), dict(preference=0), dict(preference=True)]:
            with self.assertRaises(ValueError):
                index([dict(self.rows[0], **changes)] + self.rows[1:], self.ids)

    def test_run_identity(self):
        rows = [dict(row, positive_score=-.2, negative_score=-.8, run_id="small") for row in self.rows]
        index(rows, self.ids, "small")
        with self.assertRaises(ValueError):
            index(rows, self.ids, "base")

    def test_empty_cells_and_paired_difference(self):
        negative = index([decision(d, i, .1, .7) for d, i in self.metric], self.ids)
        matrices, rates = statistics(self.metric, {"small": negative, "base": self.metric})
        self.assertEqual(len(matrices), 6)
        self.assertEqual(matrices[2]["alignscore_positive"], 60)
        self.assertEqual(matrices[3]["alignscore_positive"], 60)
        self.assertEqual([row["total"] for row in matrices], [0, 0, 60, 60, 0, 0])
        self.assertEqual([r["rate"] for r in rates], [0, 1, 1])
        self.assertEqual((rates[-1]["ci95_low"], rates[-1]["ci95_high"]), (1, 1))
        self.assertEqual(len(table(matrices).splitlines()), 7)

    def test_order_invariance_and_tie_agreement(self):
        tied = [decision(d, i, .4, .4) for d, i in self.metric]
        t = index(tied[::-1], self.ids)
        matrices, result = statistics(t, dict(small=self.metric, base=t))
        self.assertEqual(matrices[0]["alignscore_tie"], 60)
        self.assertEqual(matrices[4]["alignscore_tie"], 60)
        self.assertEqual(result[1]["rate"], 1.0)
        self.assertEqual(result[0]["rate"], 0.0)

    def test_cluster_bootstrap_against_explicit_resampling(self):
        # Rows within each dialogue are deliberately correlated.
        models = {}
        for size, n in zip(SIZES, (10, 15)):
            rows = [decision(d, i, float(int(d) < n), .5) for d, i in self.metric]
            models[size] = index(rows[::-1], self.ids)
        _, rates = statistics(self.metric, models)
        rng = np.random.default_rng(2026)
        results = []
        for _ in range(2000):
            sampled = [(self.ids[j], i) for j in rng.choice(20, 20, replace=True) for i in range(3)]
            results.append(sum((models["base"][k]["preference"] == 1) -
                               (models["small"][k]["preference"] == 1) for k in sampled) / 60)
        self.assertEqual(rates[-1]["rate"], .25)
        np.testing.assert_allclose([rates[-1]["ci95_low"], rates[-1]["ci95_high"]],
                                   np.quantile(results, [.025, .975]))
        _, identical = statistics(self.metric, {"base": models["small"], "small": models["small"]})
        self.assertEqual([identical[-1][c] for c in ("ci95_low", "rate", "ci95_high")], [0, 0, 0])

    def test_refuse_to_overwrite_different_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            publish({b: "original"})
            publish({b: "original"})
            with self.assertRaises(ValueError):
                publish({a: "never written", b: "changed"})
            self.assertFalse(a.exists())
            self.assertEqual(b.read_text(), "original")


class ExportTests(unittest.TestCase):
    def test_reject_fine_tuned_or_wrong_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path("flan-t5-small/seed-42")
            cfg = read_json(HERE / "reference" / run / "config.json")
            for change in [dict(method="paircontrast"), dict(model="google/flan-t5-base"),
                           dict(selected_step=50), dict(seed=43), dict(training={"steps": 300})]:
                path = Path(tmp) / run / "config.json"
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_text(as_json({**cfg, **change}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_likelihood(Path(tmp), "small", [])

    def test_team_path_joins_shuffled_scores_and_flags_changes(self):
        # Simulated handoff in a temp directory only. Never write to the team runs.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for size in SIZES:
                run = Path(f"flan-t5-{size}/seed-42")
                cfg = read_json(HERE / "reference" / run / "config.json")
                rows = read_rows(HERE / "reference" / run / "stress_scores.jsonl")
                cfg.pop("scores_sha256")
                if size == "base":
                    row = rows[0]
                    row.update(decision(row["dialogue_id"], row["pair_index"], -1, -1))
                (root / run).mkdir(parents=True)
                (root / run / "config.json").write_text(as_json(cfg), encoding="utf-8")
                from pairs import as_lines
                (root / run / "stress_scores.jsonl").write_text(as_lines(reversed(rows)), encoding="utf-8")
            meta = compare(FROZEN, root, root / "results")
            self.assertEqual(meta["preference_changes_vs_replay"], dict(small=0, base=1))
            compare(FROZEN, root, root / "results", verify=True)

    def test_published_counts_and_ci_from_individual_rows(self):
        # Independent implementation uses a literal 60-row join for every draw.
        meta = compare(FROZEN, verify=True)
        def choices(path):
            result = {}
            for r in read_rows(path):
                gap = r["positive_score"] - r["negative_score"]
                result[r["dialogue_id"], r["pair_index"]] = int(gap > 1e-8) - int(gap < -1e-8)
            return result

        align = choices(FROZEN / "analysis/alignscore_pairs.jsonl")
        keys = sorted(align)
        models = [choices(HERE / f"reference/flan-t5-{s}/seed-42/stress_scores.jsonl") for s in SIZES]
        wins = np.array([[int(m[k] == align[k]) for m in models] for k in keys])
        wins = np.column_stack([wins, wins[:, 1] - wins[:, 0]])
        rng = np.random.default_rng(2026)
        samples = []
        for _ in range(2000):
            positions = [3*d + j for d in rng.choice(20, 20, replace=True) for j in range(3)]
            samples.append(wins[positions].mean(axis=0))
        for i, row in enumerate(meta["agreement"]):
            self.assertEqual(row["matches"], wins[:, i].sum())
            self.assertEqual(row["rate"], wins[:, i].mean())
            np.testing.assert_allclose([row["ci95_low"], row["ci95_high"]],
                                       np.quantile(np.array(samples)[:, i], [.025, .975]), atol=1e-14)


if __name__ == "__main__":
    unittest.main()
