# Abstract and problem-statement handoff

s341418 owns the final check/edit of these sections on 28 December. The adjacent
LaTeX files are prepared text, not evidence that the final shared report is complete.

## Available now

- `problem_statement.tex`: input/output, factual-support objective, token-weighted
  MLE, the two extension questions and full-target E2 preference definition.
- `abstract_draft.tex`: approximately 250 words. It explicitly reports only the
  completed MLE findings. The five-method comparison is described as the design.
- `contribution_paragraph.tex`: a short, honest draft for the mandatory final page.
- `preview.tex`: IEEE conference wrapper for checking the fragments together with
  `../report.tex`. The preview's scope notice is for this working draft.

To rebuild the preview with Tectonic, run from this directory:

```bash
mkdir -p build
tectonic --untrusted --keep-logs --outdir build preview.tex
```

The PDF and compiler log are placed in the ignored `build/` directory. This is a
multi-file LaTeX project; keep the adjacent fragments and `../report.tex` available.
The same sources can be included in the team's IEEE project during final assembly.
After changing any included fragment, rebuild, inspect every page and update the
published `report_preview.pdf` and `preview_compile.log` together with the sources.

## Required final integration

1. Record the shared source path/commit and all five result commits. Compare split
   manifests, model revisions, settings, metric versions and hardware before using
   a combined table. Refer method-specific inconsistencies to their owners.
2. Read the actual shared methodology and conclusions. Ensure the problem statement
   describes what was implemented, with clear separation between generation quality
   (E1) and teacher-label likelihood preference (E2).
3. Replace the abstract's partial-evidence sentence and MLE-only findings with the
   strongest supported team-level findings. Keep it around 250 words. Do not state
   that contrastive methods improve factuality without the delivered measurements.
4. Preserve: low-data adaptation; one seed; teacher-label uncertainty; automatic
   metrics as proxies; exploratory subgroups. The MLE preference difference interval
   reaches zero. The positive mean-gap interval is a different result.
5. Add the citation key `zhu2025factual` to the team's bibliography or map the fragment
   to an existing equivalent entry. The preview contains the verified paper citation.
6. Merge the reviewed text into the agreed shared source, resolve duplicated definitions
   and compile the entire report. Inspect every rendered page for overflow, readable
   tables, complete references and the final contribution page. The preview's page
   count cannot certify the eventual team report's page limit.
7. Record the resulting commit, compiler outcome, page accounting and any remaining
   finding in `README.md`. The professor allows 4 main pages, up to 3 bibliography/
   appendix pages and up to 1 contribution page placed last. Include a working repo link.

## Numerical sources for this draft

| Claim | Saved evidence |
| --- | --- |
| Split and excluded overlap | `../split_manifest.json` |
| E1 means, speed, parameters | `../analysis/e1_results.csv` and both final `metrics.json` files |
| E2 53/60, 56/60 and interval | `../analysis/e2_results.csv`, `../analysis/paired_size_difference.json` |
| Source/edit group sizes | `../analysis/source_length.csv`, `../analysis/mle_difficulty.csv` |
| Factual error examples | `../analysis/examples_review.md` with original sources in `examples_to_review.md` |

## Consultation preparation

Bring the common protocol and measured MLE tables to the supervisor. Ask whether the
within-family size/resource study and the held-out factual-error preference study
provide appropriate additional exploration beyond the paper; disclose the 159-dialogue,
300-update and single-seed scope. Ask how to present uncertain teacher labels without
changing the fixed comparison. Record the actual feedback/date before changing scope.
The brief tentatively lists 16 and 23 December consultation opportunities; confirm with
the course calendar. No message has been sent and no supervisor approval is recorded.
