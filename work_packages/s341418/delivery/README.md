# s341418 delivery through 30 December

Prepared on 12 December 2026. Governing sources: the workspace copy of
`Projects2026-2027.pdf` and [PROJECT_PLAN.md](../../../PROJECT_PLAN.md), especially
Sections 5.1, 7 and 8. Dates below are in 2026, at 18:00 Europe/Rome where a deadline
is stated. The current team plan takes precedence if revised.

Read the [compiled working preview](report_preview.pdf), [validation record](validation.md)
and [archive instructions](archive.md). The preview is an individual writing aid,
not the complete team report.

## Work and evidence

| Due | Assigned work | Current state | Evidence / next action |
| --- | --- | --- | --- |
| 13 Dec | Implementation, pilot, compute feasibility | Complete | Both final pipelines already ran on 6 Dec, taking about 38 minutes in total, excluding setup/downloads. No required model run remains. See [results](../RESULTS.md). |
| 18 Dec | E1: both sizes, resources and source-length analysis | Complete | 819 predictions and seven scores per size; [E1 table](../analysis/e1_results.csv), [length groups](../analysis/source_length.csv). |
| 21–22 Dec | E2, interpretations, report fragment and reproducible individual package | Technical work complete; student review pending | 60 pairs per size; [E2 table](../analysis/e2_results.csv), [interpretations](../analysis/examples_review.md), [report fragment](../report.tex), [contribution statement](../contribution.md). |
| 23–24 Dec | Review s351677's SeqDistill package | Waiting for the package | [Review record and exact procedure](review_s351677.md). Only s341418 was available locally and on remote main at the 12 Dec inspection. |
| 25–27 Dec | Resolve findings about the MLE package | Awaiting findings | Read feedback from s359602, who reviews s341418. Record concrete fixes and evidence here. No outstanding technical defect is currently recorded. |
| 28 Dec | Check/edit shared problem statement and abstract | Owned drafts prepared; final integration waiting | [Problem statement](problem_statement.tex), [abstract draft](abstract_draft.tex), [integration notes](report_integration.md). Other methods' results and the shared report are not available yet. |
| 29 Dec | Check own archive/results and rehearse a three-minute explanation | Individual snapshot exported/verified; rehearsal materials prepared | [Archive procedure](archive.md), [speaking script and questions](oral_rehearsal.md). Regenerate after final accepted changes; human rehearsal and final assembled-report checks remain pending. |
| 30 Dec | Confirm individual and shared readiness | Individual technical delivery ready; team sign-off pending | Recheck every unfinished row and the final checklist below. Do not equate this package with all five completed studies. |

## How continuing work is handled

The existing `dnlp-s341418-progress-check` chat automation was updated on 12 December
to continue the assigned work every six hours through 30 December, 18:00 Europe/Rome.
Its ACTIVE state, six-hour interval and deadline cutoff were confirmed in the saved
configuration. Future execution still depends on the computer/app being available.
It should inspect the current plan, this record, Git status, remote branches/PRs and
real artifacts before choosing a remaining task. It must preserve completed runs.

**Confirmed input location:** the user confirmed that s351677's package and the
shared LaTeX report will be added to this same GitHub repository. Inspect its main
branch and relevant delivery PRs on each scheduled check. Their exact paths/commits
will be recorded when they arrive; no separate upload location is needed.

When s351677's package arrives, review it and save findings in this directory, with
the reviewed commit and concrete file references. Leave repairs to that package's owner.
When a shared report arrives, supply the assigned abstract/problem-statement edits and
verify that their claims match the complete tables. Record proposed edits here until
the team provides an agreed shared destination. Never fill missing experiments with
another method's values or invented numbers.

Only publish substantive changes, through a focused branch and PR with the verified
GitHub identity. Continue an open PR for the same contribution instead of opening
duplicate PRs at every scheduled check. Follow the normal team review/merge process.
No badge is promised. Unchanged checks require only a short chat update.

The computer must be on, the desktop app running and this folder accessible for local
scheduled work. A missed run does not count as completed work. End scheduled work at
the 30 December deadline and report any remaining dependency explicitly.

## What requires a person or another deliverable

- **s341418:** read the implementation and source-based interpretations, correct the
  contribution statement to reflect actual personal work, and practise answering the
  oral questions. AI preparation cannot attest to personal understanding or attendance.
- **s351677:** provide the SeqDistill package/commit for review.
- **s359602:** provide peer-review findings about the MLE package, if any.
- **Team:** provide the shared LaTeX source, all five actual result sets, and confirmed
  contribution paragraphs. All members participate in the final rehearsal/sign-off.
- **Supervisor/submission:** discuss the proposed extension scope and confirm the
  examination-session submission date. No consultation, approval, email or portal
  submission is claimed by this record.

## Final readiness checklist

- [x] Both actual MLE runs, outputs, analyses and existing acceptance evidence present.
- [x] Own report fragment and evidence-based contribution draft available.
- [x] Abstract/problem formalization and oral preparation materials drafted.
- [ ] Student has personally reviewed and corrected the contribution statement.
- [ ] s351677 review completed against an identified delivered commit.
- [ ] Findings about s341418 resolved, or explicitly documented as outstanding.
- [ ] Shared abstract/problem statement checked against all five actual studies.
- [ ] Final IEEE report checked: 4 main pages, up to 3 bibliography/appendix pages,
  and up to 1 mandatory contribution page placed last; repository link included.
- [ ] Final source/result archive regenerated after the last accepted change.
- [ ] Team rehearsal completed and every member's readiness confirmed.
- [ ] Official submission requirements and receipt confirmed by the team.

## Activity record

- **12 Dec:** inspected local files and remote main `123d906`; only the s341418
  package was present and no open PR contained a teammate delivery. Prepared the
  remaining owned writing, peer-review procedure, rehearsal material and archive tool.
  Updated and verified the existing six-hour automation to continue these tasks until
  the final deadline. No new training, test-set tuning or scope change was performed.
- **Delivery publication:** [PR #3](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/pull/3)
  contains these materials. It was open with no reviews/check runs at the follow-up
  inspection. Commit `43e8d37a6df2` was exported as an individual ZIP containing
  139 source files plus a manifest and checksum list. Extraction followed by
  `sha256sum -c SHA256SUMS` passed all 140 checksum entries; both local checkpoint
  hashes matched. The ZIP omits the large weights. Regenerate from the latest
  accepted revision for the final handoff; each archive records its own commit.
- **Follow-up:** the user confirmed that teammate inputs will arrive in this
  repository. Remote main remained `123d906` with only the s341418 package; the
  only open PR was the owned delivery PR. No new experiment, teammate result or
  peer-review finding was available.
