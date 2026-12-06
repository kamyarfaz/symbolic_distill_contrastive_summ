#!/usr/bin/env python3
"""CLI for s341418's independent MLE study; see README.md for environments."""
from __future__ import annotations
import argparse
import json
import sys
import traceback
from common import PACKAGE, run_dir, command_lock, append_event, read_json, atomic_text, now


def parser():
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest='command', required=True)
    prepare = commands.add_parser('prepare', help='Validate fixed files and export the split manifest')
    prepare.add_argument('--data-root', default='data')
    for name in ('pilot', 'train', 'predict', 'score', 'stress'):
        command = commands.add_parser(name)
        command.add_argument('--model', choices=['small', 'base'], required=True)
        command.add_argument('--seed', type=int, default=42)
        command.add_argument('--device', default='auto', help='auto, cpu or cuda:0')
        if name in ('train', 'pilot'):
            command.add_argument('--resume', action='store_true')
        if name == 'predict':
            command.add_argument('--split', choices=['test'], default='test')
        if name == 'score':
            command.add_argument('--metric', choices=['alignscore', 'unieval', 'rouge'], required=True)
    analyze = commands.add_parser('analyze')
    analyze.add_argument('--seed', type=int, default=42)
    check = commands.add_parser('check')
    check.add_argument('--stage', choices=['data', 'complete'], required=True)
    commands.add_parser('doctor', help='Inspect actual runtime availability without running an experiment')
    commands.add_parser('status', help='Refresh and print the evidence-based progress file')
    return root


def refresh_status(last=None):
    lines = ['# s341418 MLE status', '', f'Updated: {now()}', '',
             'Individual delivery: **12 December 2026**. Project target: **15 December**; recovery: **18 December**.', '',
             'Eight-hour progress review: `dnlp-s341418-progress-check` in the Codex chat.', '',
             '## Experiment evidence', '', '| Model | Training | E1 metrics | E2 scoring |', '| --- | --- | --- | --- |']
    for size in ('small', 'base'):
        directory = run_dir(size)
        config = read_json(directory / 'config.json') if (directory / 'config.json').exists() else {}
        metrics = read_json(directory / 'metrics.json') if (directory / 'metrics.json').exists() else {}
        stress = 'present; validate counts' if (directory / 'stress_scores.jsonl').exists() else 'not run'
        lines.append(f'| {size} | {config.get("status", "not run")} | {metrics.get("status", "not run")} | {stress} |')
    lines += ['', '## Latest command', '', json.dumps(last, ensure_ascii=False) if last else 'See `logs/commands.jsonl`.',
              '', '## Completion rules', '',
              '- Code and automated checks do not substitute for the two real model experiments.',
              '- Run `check --stage complete` to find missing outputs and report interpretations.',
              '- Required pipeline and exact commands: [README.md](README.md).',
              '- Current environment details and blockers: [IMPLEMENTATION_NOTES.md](IMPLEMENTATION_NOTES.md).',
              '- The report and contribution statement must distinguish AI-assisted code from student-reviewed analysis.', '']
    atomic_text(PACKAGE / 'status.md', '\n'.join(lines))


def dispatch(args):
    if args.command == 'prepare':
        import data
        manifest = data.prepare(args.data_root)
        return {'counts': manifest['counts'], 'excluded': manifest['excluded'],
                'manifest': str(PACKAGE / 'split_manifest.json')}
    if args.command == 'check':
        from validation import check_data, check_complete
        return check_data() if args.stage == 'data' else check_complete()
    if args.command == 'status':
        refresh_status()
        return {'status_file': str(PACKAGE / 'status.md')}
    if args.command == 'doctor':
        import method
        method.seed_all(42)
        return method.hardware(method.device_for())
    if args.command == 'analyze':
        from analysis import analyze
        return analyze(args.seed)
    import method
    if args.command == 'train':
        return method.train(args.model, args.seed, args.device, resume=args.resume)
    if args.command == 'predict':
        return {'predictions': len(method.predict(args.model, args.seed, args.device))}
    if args.command == 'stress':
        from analysis import summarize_stress
        from common import write_json
        rows = method.stress(args.model, args.seed, args.device)
        result = summarize_stress(rows)
        write_json(run_dir(args.model, args.seed) / 'stress_summary.json', result)
        return result
    if args.command == 'score':
        import data
        from evaluation import score_run
        result = score_run(run_dir(args.model, args.seed), args.metric,
                           data.load('test'), method.device_for(args.device))
        return {'metric': args.metric, 'scored_rows': len(result['scores'])}
    if args.command == 'pilot':
        import data
        from evaluation import score_run
        method.train(args.model, args.seed, args.device, pilot=True, resume=args.resume)
        method.predict(args.model, args.seed, args.device, pilot=True)
        directory = run_dir(args.model, args.seed, pilot=True)
        for metric in ('alignscore', 'unieval', 'rouge'):
            score_run(directory, metric, data.load('dev')[:2], method.device_for(args.device))
        rows = method.stress(args.model, args.seed, args.device, pilot=True)
        return {'pilot': True, 'model': args.model, 'dev_predictions': 2, 'dev_stress_pairs': len(rows),
                'note': 'Pilot artifacts are not final E1/E2 evidence.'}
    raise ValueError(args.command)


def main():
    args = parser().parse_args()
    event = {'argv': sys.argv[1:], 'status': 'running'}
    exit_code = 0
    try:
        with command_lock():
            append_event(PACKAGE / 'logs' / 'commands.jsonl', event)
            try:
                result = dispatch(args)
                event.update(status='succeeded', result=result)
                print(json.dumps(result, indent=2, allow_nan=False))
            except Exception as exc:
                event.update(status='failed', error=f'{type(exc).__name__}: {exc}')
                traceback.print_exc()
                exit_code = 1
            append_event(PACKAGE / 'logs' / 'commands.jsonl', event)
            refresh_status(event)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        exit_code = 1
    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
