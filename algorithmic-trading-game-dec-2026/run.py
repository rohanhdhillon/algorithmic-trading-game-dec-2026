import argparse, csv, importlib, json
from pathlib import Path
from simulator.engine import run

def load(name):
    module = importlib.import_module(name if '.' in name else 'strategies.'+name)
    return module.Strategy()

def main():
    p = argparse.ArgumentParser(description='Run a single market episode.')
    p.add_argument('--strategy', default='my_strategy')
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--steps', type=int, default=1000)
    p.add_argument('--trace', type=Path, help='Write post-run diagnostics CSV (not live observations).')
    a = p.parse_args()
    result, rows = run(load(a.strategy), a.seed, a.steps, trace=bool(a.trace))
    print(json.dumps(result.as_dict(), indent=2))
    if a.trace:
        a.trace.parent.mkdir(parents=True, exist_ok=True)
        with a.trace.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

if __name__ == '__main__': main()
