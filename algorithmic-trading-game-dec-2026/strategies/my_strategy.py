from simulator.api import Order, State

class Strategy:
    def __init__(self):
        # Store online estimates or other state here. A new instance runs each episode.
        pass

    def on_tick(self, s: State):
        # TODO: estimate fair value, account for toxicity and manage inventory.
        center = s.mid - .15*s.inventory
        half = max(2, (s.asks[0].price-s.bids[0].price)/2 - 1)
        return [Order('buy', min(round(center-half), s.asks[0].price-1), 8),
                Order('sell', max(round(center+half), s.bids[0].price+1), 8)]
