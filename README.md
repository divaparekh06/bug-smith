# Bug Smith (ongoing)

Fine-tuning a small LLM to plant a requested type of bug in a Python function.

## Quick start (CPU, no downloads of data or models)
    make setup && make test && make smoke

## Full run (use a disposable GPU notebook or VM)
    make setup-gpu
    make data       # downloads MBPP and HumanEval+
    make baseline   # rule-based baseline
    python scripts/evaluate.py --method zero
    python scripts/evaluate.py --method few
    make train
    make eval
    make demo

Final test, only once the model is frozen: `python scripts/evaluate.py --method model --split test`
(repeat with rules, zero and few).

## Layout
    configs/    settings
    src/        runner, validation, mutations, data, prompts, model
    scripts/    build data, train, evaluate
    app/        Gradio demo
    tests/      checks for the core logic
    docs/       roadmap, data card, experiment log
    results/    metrics and outputs
    data/       generated, not committed

## Know the limits
- Out of the box, training data comes from the rule mutator, so the model would only learn to imitate it.
  Add LLM-written bugs with `python scripts/build_dataset.py --candidates file.jsonl` before judging results.
- "Execution valid" does not check the bug type. Hand-label a sample of model outputs.
- `runner.py` limits time and memory but is not a security sandbox.
