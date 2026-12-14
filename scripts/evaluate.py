import argparse, json, time
from collections import Counter
from bugsmith.config import ROOT, load_config
from bugsmith.data import humaneval_items
from bugsmith.mutate import BUG_TYPES, mutants
from bugsmith.validate import check

p = argparse.ArgumentParser()
p.add_argument("--method", choices=["rules", "zero", "few", "model"], required=True)
p.add_argument("--split", choices=["val", "test"], default="val")
args = p.parse_args()
cfg = load_config()

if args.split == "test":
    items = list(humaneval_items())
else:
    items = [json.loads(l) for l in open(ROOT / "data/processed/val_functions.jsonl")]

if args.method != "rules":
    from bugsmith.model import generate, load
    model, tok = load(cfg, adapter=args.method == "model")

rows, stats, start = [], Counter(), time.time()
for item in items:
    for bug in BUG_TYPES:
        if args.method == "rules":
            buggy = next(mutants(item["code"], bug), item["code"])  # first rule, no filtering
        else:
            buggy = generate(model, tok, item["code"], bug, cfg, few_shot=args.method == "few")
        result = check(item, buggy)
        stats[result] += 1
        rows.append({"id": item["id"], "bug_type": bug, "result": result, "buggy": buggy})

name = f"{args.method}_{args.split}"
summary = {"n": len(rows), "execution_valid_rate": stats["valid"] / len(rows),
           "outcomes": dict(stats), "seconds_per_example": (time.time() - start) / len(rows)}
(ROOT / f"results/{name}.json").write_text(json.dumps(summary, indent=2))
(ROOT / f"results/{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
print(json.dumps(summary, indent=2))
