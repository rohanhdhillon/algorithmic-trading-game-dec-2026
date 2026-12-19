from simulator.api import Order, State
import numpy as np
import math

class Strategy:
    def __init__(self):
        # Store online estimates or other state here. A new instance runs each episode.
        pass

    def on_tick(self, s: State):
        # TODO: estimate fair value, account for toxicity and manage inventory.
        bid_prices = s.bids[0].price
        ask_prices = s.asks[0].price

        center = s.mid
        spread = max(np.mean(ask_prices) - np.mean(bid_prices), 2)

        inventory_adjustment = int(0.15 * s.inventory)

        my_bid = math.floor(s.bids[0].price + min(1, 1)) - inventory_adjustment
        my_ask = math.ceil(s.asks[0].price - min(1, 1)) - inventory_adjustment

        size = 12


        DEBUG = True
        if s.step < 20 and DEBUG:
            print(f"Step {s.step}: Buy at {my_bid}, Sell at {my_ask}. Center {center} and spread {spread}")
            # Print information about my state:
            print(f"total inventory is {s.inventory}")
            print(f"signal and reference are at {s.signal} and {s.reference}")

        return [
                Order('buy', my_bid, size - inventory_adjustment),
                Order('sell', my_ask, size + inventory_adjustment)]