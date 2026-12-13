# Individual archive and final review

`export_archive.py` creates a ZIP of the committed s341418 package, its recorded
results, the fixed common input data, plan, attribution and license. Every included
file is inventoried with SHA-256 and size; ZIP members are read back and checked.
The manifest identifies the exact source commit and checkpoint hashes.

This is the **individual source/results delivery**, not the final five-person
submission. Environments, downloads and large checkpoints are omitted. Existing
checkpoints are verified locally if present, but recipients must use the documented
retraining procedure to recreate them. No professor/course PDF is redistributed.

## Export after the intended changes are committed

From the repository root, using the existing Python 3.11 environment:

```bash
work_packages/s341418/.venv/bin/python \
  work_packages/s341418/delivery/export_archive.py
```

The command refuses uncommitted changes to the packaged sources. It writes
`delivery/build/s341418-delivery-<commit>.zip` and a sibling `.zip.sha256` checksum.
The build directory is ignored by Git. It does not import the training package,
download models, execute teammate code or start experiments. Prior test logs in
the ZIP remain prior evidence; archive verification is not another model run.

After extraction, `sha256sum -c SHA256SUMS` verifies the manifest and packaged files.
Follow the included package README for environment setup/reproduction. A ZIP can
verify its own contents without containing trained weights. Do not claim a fresh
reproduction was performed merely because its checksums pass.

## Final archive review on 29–30 December

1. Use the final accepted source revision and regenerate the archive after any fix.
2. Read the actual export output; preserve archive location, source commit, checksum
   and outcome in the final handoff/chat. Check extraction hashes on the exported ZIP.
3. Confirm both final run directories contain the agreed IDs, 819 predictions and
   score rows, 60 pair rows, complete metrics/resources and actual checkpoint references.
4. Confirm the shared report uses the same final tables and does not claim unsupported
   findings, student sign-off or supervisor approval.
5. In the full team archive, verify all five packages, the compiled IEEE report, its
   editable sources and bibliography, final contribution page and reproduction guide.
   This export tool intentionally packages only s341418's assigned contribution.
6. Confirm the official portal deadline and team submission receipt separately. The
   internal 30 December deadline does not establish that the portal was used.
