"""Stronger example: online signal regression and volatility-aware quoting."""
from math import sqrt
from simulator.api import Order, State

class Strategy:
    def __init__(self):
        self.prev = None
        self.xx = 2.0
        self.xy = 0.0
        self.var = 10.0
        self.flow = 0.0

    def on_tick(self, s: State):
        if self.prev is not None:
            old_mid, old_signal = self.prev
            change = s.mid - old_mid
            self.xx = .96*self.xx + .04*old_signal**2
            self.xy = .96*self.xy + .04*old_signal*change
            self.var = .96*self.var + .04*change**2
        self.prev = s.mid, s.signal
        imbalance = sum(t.size*(1 if t.side=='buy' else -1) for t in s.trades)
        self.flow = .65*self.flow + .35*imbalance
        prediction = max(-9, min(9, self.xy/max(.2,self.xx)*s.signal))
        center = s.mid + .85*prediction + .025*self.flow - .18*s.inventory
        half = max(2.5, .7*sqrt(self.var), (s.asks[0].price-s.bids[0].price)/2-1.2)
        return [Order('buy', min(round(center-half), s.asks[0].price-1), 9),
                Order('sell', max(round(center+half), s.bids[0].price+1), 9)]
