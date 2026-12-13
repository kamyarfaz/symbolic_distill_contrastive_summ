# Delivery preparation checks — 12 December 2026

## Executed for these additions

- Compiled `preview.tex` and its included fragments with **Tectonic 0.17.0** using
  `tectonic --untrusted --keep-logs --outdir build preview.tex`.
- The resulting PDF has **three pages**: the individual draft text/bibliography
  across two pages, followed by the draft contribution page. This page count is
  not a compliance check of the absent shared report.
- Rendered all three pages with Poppler and inspected them visually. The final
  log contains no overfull/underfull boxes or unresolved citation warnings.
  IEEEtran/XeTeX emits font-substitution notices during class initialization;
  the inspected output is readable. See `preview_compile.log` and `report_preview.pdf`.
- Counted **248 whitespace-delimited words** in the abstract excluding LaTeX comments.
- Parsed `export_archive.py` with Python's AST parser. This establishes syntax only;
  actual export outcomes are printed by the exporter and stored in each ZIP manifest.
- Executed the exporter on source commit `43e8d37a6df2`: 139 source files and two
  metadata/checksum files were packaged. ZIP read-back verification passed. After
  extraction, `sha256sum -c SHA256SUMS` passed all 140 listed entries. Both local
  checkpoint hashes matched the run metadata. Weights were omitted as documented.
  Later archive exports identify their own revision in `DELIVERY_MANIFEST.json`.
- Checked relative Markdown links in the new delivery guides and edited entry points;
  no missing local targets were found at inspection.
- Inspected the saved automation: ACTIVE, every six hours, ending 30 December 2026
  at 18:00 Europe/Rome. Future scheduled work is not marked executed here.

## Existing experimental evidence

The small/base experiments were completed on 6 December. The recorded 12 December
recheck contains 30 passing tests and successful complete-stage acceptance. Those
logs are unchanged. This writing/archive task did not rerun training, metric scoring
or the test suite. An inference demonstration was executed earlier on 12 December;
its actual input/output is documented in `demo.md`.

## Still unavailable

s351677's delivered package, the other team results and the assembled LaTeX report
were absent from the accessible repository at inspection. No peer-review result,
full-team report validation, human rehearsal, consultation or submission is claimed.
Use the dated delivery record to complete those steps when evidence becomes available.
