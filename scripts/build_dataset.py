"""Build verified (function, bug type) -> buggy function examples.

Default source of bugs is the rule mutator. To add LLM-written bugs, pass
--candidates file.jsonl with lines {"id": ..., "bug_type": ..., "buggy": ...}.
"""
import argparse, json, random
from collections import Counter
from bugsmith.config import ROOT, load_config
from bugsmith.data import mbpp_items, sample_items
from bugsmith.mutate import BUG_TYPES, mutants
from bugsmith.validate import check

p = argparse.ArgumentParser()
p.add_argument("--sample", action="store_true", help="tiny offline smoke test")
p.add_argument("--candidates")
args = p.parse_args()
cfg = load_config()

items = sample_items() if args.sample else list(mbpp_items(cfg["seed"]))
extra = {}
if args.candidates:
    for line in open(args.candidates):
        c = json.loads(line)
        extra.setdefault((c["id"], c["bug_type"]), []).append(c["buggy"])

random.Random(cfg["seed"]).shuffle(items)
n_val = max(1, int(len(items) * cfg["val_fraction"]))
out = ROOT / "data" / ("sample" if args.sample else "processed")
out.mkdir(parents=True, exist_ok=True)

for split, group in [("val", items[:n_val]), ("train", items[n_val:])]:
    rows, stats = [], Counter()
    for item in group:
        for bug in BUG_TYPES:
            seen = set()
            for source, pool in [("llm", extra.get((item["id"], bug), [])),
                                 ("rules", mutants(item["code"], bug))]:
                for buggy in pool:
                    if buggy not in seen and check(item, buggy) == "valid":
                        rows.append({**item, "bug_type": bug, "buggy": buggy, "source": source})
                        stats[bug] += 1
                        seen.add(buggy)
                        break  # at most one per source, function and type
    (out / f"{split}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    # Every source function, including those with no rule bug, for fair evaluation.
    (out / f"{split}_functions.jsonl").write_text("".join(json.dumps(i) + "\n" for i in group))
    print(split, len(rows), dict(stats))
