import unittest
from simulator.api import Level, Order
from simulator.exchange import Exchange
from simulator.market import Flow
from simulator.engine import run
from strategies.baseline import Strategy
from strategies.flat import Strategy as Flat

class GameTests(unittest.TestCase):
    def exchange(self, limit=10):
        return Exchange((Level(99,5),), (Level(101,5),), 0, 0, limit, 0, 1)
    def test_price_time_partial(self):
        ex = self.exchange()
        ex.submit([Order('buy',99,8)])
        ex.process((Flow('sell',99,7),))
        self.assertEqual(ex.inventory,2)
        self.assertEqual(ex.cash,-198)
        self.assertTrue(ex.fills[0].maker)
    def test_cross_and_reserve(self):
        ex = self.exchange()
        ex.submit([Order('buy',101,8),Order('buy',100,8)])
        self.assertEqual(ex.inventory,5)
        self.assertEqual(ex.cash,-510)
        ex.process((Flow('sell',99,50),))
        self.assertEqual(ex.inventory,10)
        self.assertEqual(ex.rejected,6)
    def test_self_trade_prevention(self):
        ex = self.exchange()
        ex.submit([Order('buy',100,3),Order('sell',100,3)])
        self.assertEqual(ex.inventory,0)
        self.assertEqual(len(ex.fills),0)
    def test_deterministic(self):
        self.assertEqual(run(Strategy(),123,100),run(Strategy(),123,100))
    def test_flat(self):
        result,_ = run(Flat(),7,100)
        self.assertEqual(result.score,0)
        self.assertEqual(result.pnl,0)
    def test_limit(self):
        for seed in range(10):
            result,_ = run(Strategy(),seed,100,position_limit=10)
            self.assertLessEqual(result.max_inventory,10)
    def test_invalid_order(self):
        ex = self.exchange()
        with self.assertRaises(ValueError): ex.submit([Order('buy',100,-1)])

if __name__ == '__main__': unittest.main()
