import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import check  # noqa: E402

HONEST = '''
def positions(prices):
    c = prices["close"]
    return (c > c.rolling(50).mean()).astype(float)
'''
CHEAT = '''
def positions(prices):
    return (prices["close"].shift(-1) > prices["close"]).astype(float)
'''
SNEAKY = '''
def positions(prices):
    c = prices["close"]
    return (c < c.mean()).astype(float)
'''
ALWAYS = '''
def positions(prices):
    return prices["close"] * 0 + 1
'''


def market(folder, n=1500, seed=3, drift=0.0003):
    r = np.random.default_rng(seed).normal(drift, 0.01, n)
    days = pd.bdate_range("2020-01-01", periods=n)
    pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "close": (100 * np.cumprod(1 + r)).round(4)}).to_csv(folder / "prices.csv", index=False)


def run(folder, what, *extra):
    p = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "check.py"), what, "--folder", str(folder), *extra],
                       capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


@pytest.mark.parametrize("code,word", [(HONEST, "same answer on"), (CHEAT, "uses prices from the future"), (SNEAKY, "uses prices from the future")])
def test_the_future_check(tmp_path, code, word):
    market(tmp_path)
    (tmp_path / "strategy.py").write_text(code)
    assert word in run(tmp_path, "rule")[1]


def test_a_rule_that_peeks_fails_even_when_it_looks_great(tmp_path):
    market(tmp_path)
    (tmp_path / "strategy.py").write_text(CHEAT)
    code, out = run(tmp_path, "rule")
    assert code == 1 and "nothing below counts" in out
    assert "means stop" in out and "alphadesk audit" not in out


def test_it_says_when_doing_nothing_was_better(tmp_path):
    market(tmp_path, drift=0.001)
    (tmp_path / "strategy.py").write_text(HONEST.replace("rolling(50)", "rolling(3)"))
    assert "just holding made more money" in run(tmp_path, "rule")[1]


def test_holding_the_market_is_not_a_rule(tmp_path):
    market(tmp_path)
    (tmp_path / "strategy.py").write_text(ALWAYS)
    assert "no rule to test" in run(tmp_path, "rule")[1]


def test_monkeys_let_1_empty_rule_in_20_through():
    """On random prices a rule with no edge should beat 95% of the monkeys about 5% of the time."""
    rng, hits, runs = np.random.default_rng(1), 0, 300
    for _ in range(runs):
        m = rng.normal(0.0003, 0.01, 600)
        p = np.repeat(rng.integers(0, 2, 120), 5).astype(float)
        s = check.sharpe(check.returns_of(p, m, 0), 252)
        beat = np.mean([check.sharpe(check.returns_of(np.roll(p, k), m, 0), 252) < s for k in rng.integers(12, 588, 200)])
        hits += beat >= 0.95
    assert 0.02 < hits / runs < 0.09


def test_a_position_earns_the_next_day_not_the_same_day():
    market_returns = np.array([0.0, 0.10, -0.05, 0.02])
    assert np.allclose(check.returns_of(np.array([1.0, 0.0, 1.0, 1.0]), market_returns, 0), [0, 0.10, 0, 0.02])
    assert np.allclose(check.returns_of(np.array([1.0, 1.0, 1.0, 1.0]), market_returns, 0.001), [0, 0.099, -0.05, 0.02])


def test_worst_drop():
    assert check.worst_drop(np.array([0.10, -0.50, 0.20])) == pytest.approx(-0.5)
    assert check.worst_drop(np.array([-0.10, 0.20])) == pytest.approx(-0.1)
    assert check.worst_drop(np.array([0.01, 0.02])) == pytest.approx(0)


def test_prices_with_holes_and_repeats(tmp_path):
    market(tmp_path)
    assert run(tmp_path, "prices")[0] == 0
    p = tmp_path / "prices.csv"
    df = pd.read_csv(p)
    pd.concat([df, df.tail(1)]).to_csv(p, index=False)
    code, out = run(tmp_path, "prices")
    assert code == 1 and "appear twice" in out
    df.drop(index=range(100, 160)).to_csv(p, index=False)
    assert "hole longer" in run(tmp_path, "prices")[1]
    df.assign(close=df["close"].where(df.index != 50, 0)).to_csv(p, index=False)
    assert run(tmp_path, "prices")[0] == 1
    (tmp_path / "strategy.py").write_text(HONEST)
    assert "python check.py prices" in run(tmp_path, "rule")[1]


def test_size_gets_smaller_with_the_limit(tmp_path):
    market(tmp_path)
    (tmp_path / "strategy.py").write_text(HONEST)
    run(tmp_path, "rule")
    small, full = (run(tmp_path, "size", "--limit", str(x))[1] for x in (3, 90))
    assert int(small.split("put in ")[1].split("%")[0]) < 60
    assert "all of the money" in full
    assert run(tmp_path, "size")[0] == 1


def test_live(tmp_path):
    market(tmp_path)
    (tmp_path / "strategy.py").write_text(HONEST)
    run(tmp_path, "rule")
    prices = check.load_prices(tmp_path)
    pos = check.load_rule(tmp_path)(prices)
    last = prices.index[-40:]
    orders = pd.DataFrame({"date": last.strftime("%Y-%m-%d"), "position": pos[last].to_numpy(), "price": prices["close"][last].to_numpy()})
    orders.to_csv(tmp_path / "orders.csv", index=False)
    code, out = run(tmp_path, "live")
    assert code == 0 and "all 40 days match" in out
    orders.loc[5, "position"] = 1 - orders.loc[5, "position"]
    orders.to_csv(tmp_path / "orders.csv", index=False)
    assert "on 1 of 40 days" in run(tmp_path, "live")[1]


def test_live_reads_a_note_and_days_without_a_price(tmp_path):
    market(tmp_path)
    (tmp_path / "strategy.py").write_text(HONEST)
    run(tmp_path, "rule")
    prices = check.load_prices(tmp_path)
    pos = check.load_rule(tmp_path)(prices)
    last = prices.index[-25:]
    price = prices["close"][last].where(pos.diff()[last] != 0)
    price.iloc[0] = prices["close"][last[0]]
    pd.DataFrame({"date": last.strftime("%Y-%m-%d"), "position": pos[last].to_numpy(), "price": price.to_numpy(),
                  "note": ["skipped, was on a plane"] + [""] * 24}).to_csv(tmp_path / "orders.csv", index=False)
    code, out = run(tmp_path, "live")
    assert code == 0 and "all 25 days match" in out and "nan" not in out


def test_live_survives_a_dividend_and_a_missing_price(tmp_path):
    market(tmp_path)
    (tmp_path / "strategy.py").write_text(HONEST)
    run(tmp_path, "rule")
    prices = check.load_prices(tmp_path)
    pos = check.load_rule(tmp_path)(prices)
    last = prices.index[-60:]
    seen = prices["close"][last].to_numpy()
    orders = pd.DataFrame({"date": last.strftime("%Y-%m-%d"), "position": pos[last].to_numpy(), "close": seen, "price": seen})
    assert pos[last].diff().abs().sum() > 0
    shifted = prices.reset_index()
    shifted["close"] *= 0.98
    shifted.to_csv(tmp_path / "prices.csv", index=False)
    orders.to_csv(tmp_path / "orders.csv", index=False)
    assert "on average 0.00%" in run(tmp_path, "live")[1]
    orders.drop(columns="close").to_csv(tmp_path / "orders.csv", index=False)
    assert "on average 0.00%" not in run(tmp_path, "live")[1]
    orders.assign(price="").to_csv(tmp_path / "orders.csv", index=False)
    code, out = run(tmp_path, "live")
    assert "can't be checked" in out and "nan" not in out


def test_today(tmp_path):
    days = pd.bdate_range(end=pd.Timestamp.now().normalize(), periods=300)
    close = np.r_[np.full(299, 100.0), 101.0]
    pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "close": close}).to_csv(tmp_path / "prices.csv", index=False)
    (tmp_path / "strategy.py").write_text(HONEST)
    code, out = run(tmp_path, "today")
    assert code == 0 and "wants 100% of the money" in out and out.strip().endswith("buy")
    old = pd.bdate_range("2020-01-01", periods=300)
    pd.DataFrame({"date": old.strftime("%Y-%m-%d"), "close": close}).to_csv(tmp_path / "prices.csv", index=False)
    code, out = run(tmp_path, "today")
    assert code == 1 and "update it first" in out


@pytest.mark.parametrize("what", ["prices", "rule", "size", "today", "live"])
def test_an_empty_folder_gets_a_plain_answer(tmp_path, what):
    code, out = run(tmp_path, what, *(["--limit", "10"] if what == "size" else []))
    assert code == 1 and "isn't there yet" in out and "Traceback" not in out
