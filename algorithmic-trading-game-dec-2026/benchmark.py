import argparse, csv
from pathlib import Path
from statistics import mean, stdev
from math import sqrt
from run import load
from simulator.engine import run

def main():
    p = argparse.ArgumentParser(description='Paired-seed strategy benchmark.')
    p.add_argument('--strategy', default='my_strategy')
    p.add_argument('--compare', nargs='+', help='Override --strategy with multiple strategies.')
    p.add_argument('--seeds', type=int, default=30)
    p.add_argument('--start-seed', type=int, default=0)
    p.add_argument('--holdout', action='store_true', help='Start at seed 10000 (avoid during tuning).')
    p.add_argument('--steps', type=int, default=1000)
    p.add_argument('--csv', type=Path)
    a = p.parse_args()
    if a.seeds < 1 or a.steps < 1: p.error('seeds and steps must be positive')
    names = a.compare or [a.strategy]
    start = 10000 if a.holdout else a.start_seed
    data = {}
    rows = []
    print(f'{a.seeds} episodes x {a.steps} ticks; seeds {start}..{start+a.seeds-1}')
    print(f'{"Strategy":<20} {"Mean score":>12} {"Mean P&L":>12} {"P&L SD":>10} {"Win %":>7} {"RMS inv":>9} {"Drawdown":>10} {"Worst score":>12}')
    for name in names:
        results = [run(load(name), seed, a.steps)[0] for seed in range(start, start+a.seeds)]
        data[name] = results
        scores = [r.score for r in results]; pnls = [r.pnl for r in results]
        sd = stdev(pnls) if len(pnls)>1 else 0
        print(f'{name:<20} {mean(scores):12.1f} {mean(pnls):12.1f} {sd:10.1f} {100*mean(p>0 for p in pnls):6.1f}% {mean(r.rms_inventory for r in results):9.1f} {mean(r.max_drawdown for r in results):10.1f} {min(scores):12.1f}')
        rows.extend(dict(strategy=name, **r.as_dict()) for r in results)
    if len(names)>1:
        for name in names[1:]:
            delta = [b.score-a.score for a,b in zip(data[names[0]],data[name])]
            se = stdev(delta)/sqrt(len(delta)) if len(delta)>1 else float('nan')
            print(f'{name} minus {names[0]}: paired mean score {mean(delta):+.1f}, SE {se:.1f}')
    if a.csv:
        a.csv.parent.mkdir(parents=True, exist_ok=True)
        with a.csv.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

if __name__ == '__main__': main()
