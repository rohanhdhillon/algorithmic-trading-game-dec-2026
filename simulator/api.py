"""Public strategy API. Prices, cash and P&L are expressed in integer price ticks."""
from dataclasses import dataclass
from typing import Protocol, Sequence

@dataclass(frozen=True)
class Level:
    price: int
    size: int

@dataclass(frozen=True)
class Order:
    side: str   # 'buy' or 'sell'
    price: int  # limit price; crossing the book is allowed
    size: int

@dataclass(frozen=True)
class Trade:
    side: str   # aggressor side
    price: int
    size: int

@dataclass(frozen=True)
class Fill:
    side: str   # YOUR side
    price: int
    size: int
    maker: bool

@dataclass(frozen=True)
class State:
    step: int
    horizon: int
    bids: tuple[Level, ...]
    asks: tuple[Level, ...]
    signal: float
    reference: float
    trades: tuple[Trade, ...]  # previous round's prints, including your trades
    fills: tuple[Fill, ...]   # previous round's own fills
    inventory: int
    cash: int
    position_limit: int
    maker_fee: int
    taker_fee: int

    @property
    def mid(self) -> float:
        return (self.bids[0].price + self.asks[0].price) / 2

class Strategy(Protocol):
    def on_tick(self, state: State) -> Sequence[Order]: ...
