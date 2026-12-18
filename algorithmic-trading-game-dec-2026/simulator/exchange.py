"""One-round price/time-priority exchange with finite depth and partial fills."""
from dataclasses import dataclass
from .api import Fill, Level, Order, Trade
from .market import Flow

@dataclass
class Resting:
    side: str
    price: int
    size: int
    own: bool
    sequence: int

class Exchange:
    def __init__(self, bids: tuple[Level, ...], asks: tuple[Level, ...], inventory: int,
                 cash: int, limit: int, maker_fee: int, taker_fee: int):
        self.inventory, self.cash, self.limit = inventory, cash, limit
        self.maker_fee, self.taker_fee = maker_fee, taker_fee
        self.book = [Resting(side, l.price, l.size, False, i)
                     for side, levels in [('buy', bids), ('sell', asks)] for i, l in enumerate(levels)]
        self.fills: list[Fill] = []
        self.trades: list[Trade] = []
        self.submitted = 0
        self.rejected = 0
        self.seq = 10

    def _fill(self, side: str, price: int, size: int, maker: bool):
        self.inventory += size if side == 'buy' else -size
        self.cash += (-price if side == 'buy' else price) * size
        self.cash -= (self.maker_fee if maker else self.taker_fee) * size
        assert abs(self.inventory) <= self.limit
        self.fills.append(Fill(side, price, size, maker))

    def _match(self, side: str, price: int, size: int, own: bool) -> int:
        opposite = 'sell' if side == 'buy' else 'buy'
        eligible = sorted((o for o in self.book if o.side == opposite and o.size > 0
                           and (o.price <= price if side == 'buy' else o.price >= price)),
                          key=lambda o: (o.price if side == 'buy' else -o.price, o.sequence))
        for o in eligible:
            if not size: break
            if own and o.own:
                # Self-trade prevention: cancel the incoming remainder.
                return 0
            n = min(size, o.size)
            o.size -= n
            size -= n
            self.trades.append(Trade(side, o.price, n))
            if own: self._fill(side, o.price, n, False)
            elif o.own: self._fill(opposite, o.price, n, True)
        return size

    def submit(self, orders):
        orders = tuple(orders)
        if len(orders) > 8: raise ValueError('at most 8 orders per tick')
        for o in orders:
            if (not isinstance(o, Order) or o.side not in ('buy','sell') or
                type(o.price) is not int or type(o.size) is not int or
                not 1 <= o.price <= 100000 or not 1 <= o.size <= 50):
                raise ValueError(f'invalid order: {o!r}')
            self.submitted += o.size
            # Reserve room for every same-side resting order, even if all execute.
            reserved = sum(r.size for r in self.book if r.own and r.side == o.side)
            room = self.limit - (self.inventory if o.side == 'buy' else -self.inventory) - reserved
            size = min(o.size, max(0, room))
            self.rejected += o.size - size
            if size:
                remainder = self._match(o.side, o.price, size, True)
                if remainder:
                    self.book.append(Resting(o.side, o.price, remainder, True, self.seq))
                    self.seq += 1

    def process(self, flow: tuple[Flow, ...]):
        for f in flow:
            self._match(f.side, f.limit, f.size, False)
