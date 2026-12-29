# Local summarization demonstration

Use the existing trained checkpoint on the original machine. This performs inference
on your supplied dialogue; it does not change benchmark outputs or retrain the model.
The checkpoint and environment are locally available but intentionally absent from Git.
A fresh checkout requires the reproduction procedure in [README.md](../README.md).

From the repository root:

```bash
work_packages/s341418/.venv/bin/python - <<'PY'
import sys
sys.path.insert(0, 'work_packages/s341418')
import method

method.seed_all(42)
device = method.device_for('auto')
_, config, model, tokenizer = method.trained_model('base', 42, device)
dialogue = '''Anna: Can we meet at the library tomorrow at 3 pm?
Ben: I have a class until 3:30. How about 4 pm?
Anna: That works. Please bring the project notes.
Ben: Sure, see you at the library at 4.'''
result = method.generate_rows(
    model, tokenizer, [{'id': 'demo', 'dialogue': dialogue}], device, config['run_id']
)[0]
print('Device:', device)
print('Summary:', result['prediction'])
print('Source truncated:', result['source_truncated'])
PY
```

This exact dialogue was run in the chat on 12 December on `cuda:0`. Actual output:

> Anna and Ben will meet at the library at 4 pm tomorrow to bring project notes.

The source was not truncated. The model preserves the agreed meeting time, though
its wording is awkward and does not explicitly retain Ben as the person bringing
the notes. This is a demonstration of execution, not a new factual-accuracy benchmark.
Replace the dialogue to inspect another example. Use `device_for('cpu')` for an
explicit CPU attempt; CPU performance is not established by the GPU demonstration.
