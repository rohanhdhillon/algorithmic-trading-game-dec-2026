from simulator.api import Order, State

class Strategy:
    """Inventory-skewed, two-sided quoting; ignores predictive signals."""
    def on_tick(self, s: State):
        center = s.mid - .14*s.inventory
        half = max(2, (s.asks[0].price-s.bids[0].price)/2 - 1)
        return [Order('buy', min(round(center-half), s.asks[0].price-1), 8),
                Order('sell', max(round(center+half), s.bids[0].price+1), 8)]
