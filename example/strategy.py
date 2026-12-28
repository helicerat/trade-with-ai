"""Buy the dip: after 3 down days in a row, hold the market for the next 5 days."""


def positions(prices):
    down = prices["close"].pct_change() < 0
    three = down & down.shift(1, fill_value=False) & down.shift(2, fill_value=False)
    return three.astype(float).rolling(5, min_periods=1).max()
