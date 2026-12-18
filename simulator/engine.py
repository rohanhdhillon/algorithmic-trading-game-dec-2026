"""Reproducible evaluation; strategy sees only the public State."""
from dataclasses import dataclass, asdict
from statistics import mean
from math import sqrt
from .api import State
from .exchange import Exchange
from .market import tape

@dataclass(frozen=True)
class Result:
    seed: int
    pnl: float
    score: float
    max_drawdown: float
    rms_inventory: float
    max_inventory: int
    terminal_inventory: int
    maker_volume: int
    taker_volume: int
    fill_rate: float
    rejected_volume: int
    maker_markout_5: float | None
    def as_dict(self): return asdict(self)


def run(strategy, seed=0, horizon=1000, position_limit=60, trace=False):
    if horizon < 1 or position_limit < 1: raise ValueError('positive horizon and limit required')
    frames = tape(seed, horizon)
    inventory = cash = maker = taker = submitted = rejected = 0
    trades = fills = ()
    equities, inventories, markouts, rows = [], [], [], []
    maker_fee, taker_fee = 0, 1
    for t, f in enumerate(frames):
        state = State(t, horizon, f.bids, f.asks, f.signal, f.reference, trades, fills,
                      inventory, cash, position_limit, maker_fee, taker_fee)
        ex = Exchange(f.bids, f.asks, inventory, cash, position_limit, maker_fee, taker_fee)
        ex.submit(strategy.on_tick(state))
        ex.process(f.flow)
        inventory, cash = ex.inventory, ex.cash
        trades, fills = tuple(ex.trades), tuple(ex.fills)
        submitted += ex.submitted
        rejected += ex.rejected
        for fill in fills:
            if fill.maker:
                maker += fill.size
                mark = frames[min(t+4, horizon-1)].after
                markouts.append(((mark-fill.price) * (1 if fill.side == 'buy' else -1), fill.size))
            else: taker += fill.size
        equities.append(cash + inventory * f.after)
        inventories.append(inventory)
        if trace:
            rows.append(dict(step=t, bid=state.bids[0].price, ask=state.asks[0].price,
                             signal=state.signal, reference=state.reference, inventory=inventory,
                             cash=cash, equity=equities[-1], maker_volume=sum(x.size for x in fills if x.maker),
                             taker_volume=sum(x.size for x in fills if not x.maker)))
    peak = drawdown = 0.0
    for equity in equities:
        peak = max(peak, equity)
        drawdown = max(drawdown, peak-equity)
    pnl = equities[-1]  # remaining inventory settles at final fundamental
    rms = sqrt(mean(q*q for q in inventories))
    score = pnl - .003 * sum(q*q for q in inventories)
    result = Result(seed, pnl, score, drawdown, rms, max(map(abs,inventories)), inventory,
                    maker, taker, (maker+taker)/submitted if submitted else 0.0, rejected,
                    sum(m*n for m,n in markouts)/maker if maker else None)
    return result, rows
