"""Engine-only market generator. Avoid reading this if you want a blind challenge."""
from dataclasses import dataclass
from random import Random
from math import exp
from .api import Level

@dataclass(frozen=True)
class Flow:
    side: str
    limit: int
    size: int

@dataclass(frozen=True)
class Frame:
    bids: tuple[Level, ...]
    asks: tuple[Level, ...]
    signal: float
    reference: float
    before: float
    after: float
    flow: tuple[Flow, ...]
    regime: int

# drift persistence, shock volatility, signal strength, informed fraction, flow rate, spread
REGIMES = ((.12, 2.0, .6, .16, 5, 4), (.76, 4.8, 1.3, .45, 5, 7),
           (-.40, 3.0, -.9, .30, 7, 5), (.40, 8.0, .35, .66, 4, 9))

def tape(seed: int, horizon: int) -> tuple[Frame, ...]:
    rng = Random(seed)
    value = 10000 + rng.gauss(0, 12)
    velocity = 0.0
    reference = value + rng.gauss(0, 5)
    regime = rng.randrange(len(REGIMES))
    frames = []
    for t in range(horizon):
        if rng.random() < .018:
            regime = rng.choice([r for r in range(len(REGIMES)) if r != regime])
        persistence, vol, strength, informed, rate, spread = REGIMES[regime]
        # Signal partially observes the next innovation; relationship changes across regimes.
        innovation = rng.gauss(0, 1)
        signal = strength * innovation + rng.gauss(0, .9)
        reference += .33 * (value - reference) + rng.gauss(0, 1.7)
        midpoint = round(.72 * value + .28 * reference + rng.gauss(0, 2.2))
        half = max(2, spread + rng.choice((-1, 0, 0, 1)))
        bids = tuple(Level(midpoint - half - 3*i, rng.randint(3, 15)) for i in range(4))
        asks = tuple(Level(midpoint + half + 3*i, rng.randint(3, 15)) for i in range(4))
        velocity = persistence * velocity + vol * innovation
        after = value + velocity + .006 * (10000 - value)
        if rng.random() < .009:
            after += rng.choice((-1, 1)) * rng.uniform(12, 32)
        flow = []
        for _ in range(max(0, rate + rng.randint(-3, 3))):
            if rng.random() < informed:
                # Informed traders see the new value with independent noise.
                reservation = after + rng.gauss(0, 2.8)
                side = 'buy' if reservation >= midpoint else 'sell'
                limit = int(reservation) if side == 'buy' else int(-(-reservation // 1))
                size = rng.randint(3, 14)
            else:
                side = rng.choice(('buy', 'sell'))
                reach = half + rng.choice((-2, 0, 0, 2, 5, 8, 12))
                limit = midpoint + reach if side == 'buy' else midpoint - reach
                size = rng.randint(1, 12)
            flow.append(Flow(side, limit, size))
        frames.append(Frame(bids, asks, signal, reference, value, after, tuple(flow), regime))
        value = after
    return tuple(frames)
