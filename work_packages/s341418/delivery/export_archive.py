"""Export committed s341418 source/results and shared inputs with verified hashes.

Run with Python 3.11+ from any directory. No training, network or teammate code runs.
The ZIP is an individual package snapshot, not the complete team submission.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path('work_packages/s341418')
SOURCES = [str(PACKAGE), 'PROJECT_PLAN.md', 'README.md', 'INITIAL_REVIEW.md',
           'LICENSE', 'data/samsum_contrast_200.jsonl', 'data/samsum.test.json']


def git(*args: str) -> str:
    return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True)


def digest(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main() -> None:
    dirty = git('status', '--porcelain', '--untracked-files=normal', '--', *SOURCES)
    if dirty.strip():
        raise SystemExit('Commit the intended package/shared-input changes first. '
                         'The exporter requires a clean source snapshot.\n' + dirty)
    commit = git('rev-parse', 'HEAD').strip()
    files = sorted(name for name in git('ls-files', '-z', '--', *SOURCES).split('\0') if name)
    required = {str(PACKAGE / 'report.tex'), str(PACKAGE / 'config.json'),
                str(PACKAGE / 'split_manifest.json'), 'PROJECT_PLAN.md',
                'data/samsum_contrast_200.jsonl', 'data/samsum.test.json', 'LICENSE'}
    if not required.issubset(files):
        raise SystemExit(f'Missing tracked inputs: {sorted(required - set(files))}')
    payloads = {}
    for name in files:
        path = ROOT / name
        if path.is_symlink() or not path.is_file():
            raise SystemExit(f'Expected an ordinary tracked file: {name}')
        if not path.resolve().is_relative_to(ROOT):
            raise SystemExit(f'Source outside repository: {name}')
        payloads[name] = path.read_bytes()
    inventory = {name: {'sha256': hashlib.sha256(value).hexdigest(), 'bytes': len(value)}
                 for name, value in payloads.items()}
    checkpoints = {}
    for size in ('small', 'base'):
        run = PACKAGE / 'runs' / f'flan-t5-{size}' / 'seed-42'
        config = json.loads(payloads[str(run / 'config.json')])
        checkpoint = ROOT / run / config['selected_checkpoint']
        if not checkpoint.resolve().is_relative_to((ROOT / run).resolve()):
            raise SystemExit('Invalid checkpoint path in run metadata')
        weights = []
        for name, expected in config['checkpoint_weights_sha256'].items():
            path = checkpoint / name
            if not path.resolve().is_relative_to(checkpoint.resolve()):
                raise SystemExit('Invalid checkpoint weight path')
            present = path.is_file()
            matches = digest(path) == expected if present else None
            if present and not matches:
                raise SystemExit(f'Local checkpoint hash mismatch: {path}')
            weights.append({'file': name, 'sha256': expected,
                            'present_on_export_machine': present,
                            'hash_verified_on_export_machine': matches})
        checkpoints[size] = {'selected_update': config['selected_update'],
                             'path_in_reproduction_checkout': str(run / config['selected_checkpoint']),
                             'included_in_zip': False, 'weights': weights}
    manifest = {
        'kind': 's341418-individual-source-results-delivery',
        'repository': 'https://github.com/kamyarfaz/symbolic_distill_contrastive_summ',
        'source_commit': commit,
        'created_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'files': inventory,
        'checkpoints': checkpoints,
        'reproduction_guide': str(PACKAGE / 'README.md'),
        'unfinished_work_record': str(PACKAGE / 'delivery/README.md'),
        'scope': 'Only the s341418 package and required shared inputs. '
                 'Existing test and experiment logs are historical evidence. '
                 'This export does not rerun training, metrics or acceptance checks.',
        'omitted': ['Local environments and downloaded assets', 'Large model checkpoints',
                    'Teammate packages and final shared report',
                    'Professor PDF and paper PDF; see project references'],
    }
    payloads['DELIVERY_MANIFEST.json'] = (json.dumps(manifest, indent=2, allow_nan=False) + '\n').encode()
    payloads['SHA256SUMS'] = ''.join(
        f'{hashlib.sha256(value).hexdigest()}  {name}\n'
        for name, value in sorted(payloads.items())
    ).encode()
    output = ROOT / PACKAGE / 'delivery/build'
    output.mkdir(parents=True, exist_ok=True)
    destination = output / f's341418-delivery-{commit[:12]}.zip'
    with tempfile.TemporaryDirectory(prefix='archive-', dir=output) as temporary:
        archive = Path(temporary) / 'delivery.zip'
        with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as zipped:
            for name, value in sorted(payloads.items()):
                zipped.writestr(name, value)
        with zipfile.ZipFile(archive) as zipped:
            if zipped.testzip() is not None or set(zipped.namelist()) != set(payloads):
                raise SystemExit('Archive integrity/member verification failed')
            for name, value in payloads.items():
                if hashlib.sha256(zipped.read(name)).digest() != hashlib.sha256(value).digest():
                    raise SystemExit(f'Archive content verification failed: {name}')
        archive.replace(destination)
    checksum = digest(destination)
    destination.with_suffix('.zip.sha256').write_text(f'{checksum}  {destination.name}\n')
    print(json.dumps({'archive': str(destination), 'sha256': checksum,
                      'source_commit': commit, 'source_files': len(inventory),
                      'zip_members': len(payloads), 'contents_verified': True,
                      'checkpoints_included': False}, indent=2))


if __name__ == '__main__':
    main()
