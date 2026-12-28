"""The checks for the roadmap. Claude writes the strategy, this file tests it.

    python check.py prices            job 1: is the price file safe to use
    python check.py rule              job 3: does the rule pass, writes backtest.csv
    python check.py size --limit 15   job 5: how much money to put in if you can lose 15%
    python check.py today             job 6: what the rule wants after the last close
    python check.py live              job 7: the month on paper against the backtest

Everything is read from the work/ folder (--folder to change it).

work/prices.csv     date, close
work/strategy.py    1 function: positions(prices) -> how much of your money is in the market
                    after each day's close, from -1 (all short) to 1 (all in). It may use prices
                    up to that day and nothing later
work/orders.csv     date, position, close, price, note. The close is what it was that evening, the
                    price is what you could get
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

MONKEYS = 1000
MARKS = {"pass": "✓", "warn": "!", "fail": "✕"}


class Problem(Exception):
    pass


def line(result: str, name: str, text: str) -> str:
    print(f"  {MARKS[result]} {name:<10}{text}")
    return result


# ---------------------------------------------------------------- reading


def read_csv(path: Path, need: list[str]) -> pd.DataFrame:
    if not path.exists():
        raise Problem(f"{path} isn't there yet")
    df = pd.read_csv(path)
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in need if c not in df.columns]
    if missing:
        raise Problem(f"{path.name} needs a column called {' and '.join(missing)}, it has {', '.join(df.columns)}")
    try:
        df["date"] = pd.to_datetime(df["date"])
    except (ValueError, TypeError):
        raise Problem(f"{path.name}: the dates should look like 2026-12-28") from None
    return df.set_index("date")


def load_prices(folder: Path) -> pd.DataFrame:
    df = read_csv(folder / "prices.csv", ["date", "close"])
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    if df.index.duplicated().any() or not df.index.is_monotonic_increasing or not (df["close"] > 0).all():
        raise Problem("prices.csv has problems, run: python check.py prices")
    return df


def load_rule(folder: Path):
    path = folder / "strategy.py"
    if not path.exists():
        raise Problem(f"{path} isn't there yet")
    spec = importlib.util.spec_from_file_location("strategy", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "positions"):
        raise Problem("strategy.py needs a function called positions(prices)")

    def rule(prices: pd.DataFrame) -> pd.Series:
        p = pd.Series(module.positions(prices.copy()))
        if len(p) != len(prices):
            raise Problem(f"positions() gave {len(p)} rows for {len(prices)} days, it should give 1 per day")
        p.index = prices.index
        return p.astype(float).fillna(0.0)

    return rule


# ---------------------------------------------------------------- numbers


def days_per_year(index: pd.DatetimeIndex) -> float:
    years = (index[-1] - index[0]).days / 365.25
    return (len(index) - 1) / years if years > 0 else 252.0


def sharpe(r: np.ndarray, per_year: float) -> float:
    """Return divided by how bumpy it was, per year. Interest on cash isn't taken off, so it reads a bit high."""
    s = r.std()
    return float(r.mean() / s * math.sqrt(per_year)) if s > 1e-12 else 0.0


def yearly(r: np.ndarray, per_year: float) -> float:
    return float(np.exp(np.log1p(np.maximum(r, -0.9999)).mean() * per_year) - 1)


def worst_drop(r: np.ndarray, axis: int = -1) -> np.ndarray:
    wealth = np.cumprod(1 + r, axis=axis)
    peak = np.maximum(np.maximum.accumulate(wealth, axis=axis), 1.0)
    return (wealth / peak - 1).min(axis=axis)


def returns_of(position: np.ndarray, market: np.ndarray, cost: float) -> np.ndarray:
    """position[t] was decided after the close of day t, so it earns day t+1."""
    held = np.r_[0.0, position[:-1]]
    return held * market - cost * np.abs(np.diff(np.r_[0.0, held]))


def paths(r: np.ndarray, days: int, n: int = 5000, block: int = 21, seed: int = 1) -> np.ndarray:
    """n possible futures of ``days`` days, built from month-long pieces of the past."""
    rng = np.random.default_rng(seed)
    k = math.ceil(days / block)
    start = rng.integers(0, len(r), size=(n, k))
    index = (start[:, :, None] + np.arange(block)[None, None, :]) % len(r)
    return r[index].reshape(n, -1)[:, :days]


# ---------------------------------------------------------------- job 1


def check_prices(folder: Path, args) -> list[str]:
    df = load_prices(folder)
    n = len(df)
    if n < 30:
        raise Problem(f"prices.csv has {n} rows, that's too few to test anything")
    c, day = df["close"], lambda d: d.strftime("%Y-%m-%d")
    print(f"\nprices.csv   {n:,} days, {day(df.index.min())} to {day(df.index.max())}\n")
    out = []
    dup, order = int(df.index.duplicated().sum()), df.index.is_monotonic_increasing
    out.append(line("pass" if not dup and order else "fail", "dates",
                    "each date once, in order" if not dup and order else
                    f"{dup} dates appear twice" if dup else "the dates aren't in order"))
    bad = int((~(c > 0)).sum())
    out.append(line("fail" if bad else "pass", "values", f"{bad} prices are empty, zero or negative" if bad else "every price is a number above zero"))
    if bad or dup or not order:
        return out
    gap = pd.Series(df.index[1:] - df.index[:-1], index=df.index[1:]).dt.days
    usual = float(gap.median())
    holes = gap[gap > max(5, 5 * usual)]
    out.append(line("warn" if len(holes) else "pass", "gaps",
                    f"{len(holes)} {'hole' if len(holes) == 1 else 'holes'} longer than {int(max(5, 5 * usual))} days, the longest is {int(holes.max())} days before {day(holes.idxmax())}"
                    if len(holes) else "no holes in the dates"))
    r = c.pct_change().dropna()
    same = (r == 0).astype(int)
    run = int(same.groupby((same == 0).cumsum()).sum().max())
    out.append(line("warn" if run >= 5 else "pass", "stuck", f"the price didn't move for {run} days in a row" if run >= 5 else "the price keeps moving"))
    top = r.reindex(r.abs().sort_values(ascending=False).index)[:5]
    print("\nthe 5 biggest days. Look 2 of them up: did the market do that?")
    for d, x in top.items():
        print(f"    {day(d)}  {x:+.1%}")
    print("\nThis script can't see what's missing. If you built the file from today's list of stocks, the ones that died aren't in it.")
    return out


# ---------------------------------------------------------------- job 3


def check_rule(folder: Path, args) -> list[str]:
    prices = clean(load_prices(folder))
    rule = load_rule(folder)
    cost = args.cost / 100
    pos = rule(prices)
    per_year = days_per_year(prices.index)
    market = prices["close"].pct_change().fillna(0.0).to_numpy()
    p = pos.to_numpy()
    if np.abs(p).max() > 1 + 1e-9:
        raise Problem(f"the rule holds up to {np.abs(p).max():.1f}x of your money. Keep it between -1 and 1, so you never trade with borrowed money")
    if np.abs(p).max() < 1e-9:
        raise Problem("the rule never buys anything")
    r = returns_of(p, market, cost)
    s = sharpe(r, per_year)
    span = f"{prices.index[0].year}-{prices.index[-1].year}"
    print(f"\nstrategy.py   {len(prices):,} days, {span}, in the market on {np.mean(np.abs(p) > 1e-9):.0%} of them")
    print(f"{args.cost}% cost per trade, money in cash earns nothing\n")
    print(f"{'':14}{'your rule':>12}{'just holding':>15}")
    for name, a, b in [("per year", f"{yearly(r, per_year):.1%}", f"{yearly(market, per_year):.1%}"),
                       ("worst drop", f"{worst_drop(r):.0%}", f"{worst_drop(market):.0%}"),
                       ("Sharpe", f"{s:.2f}", f"{sharpe(market, per_year):.2f}")]:
        print(f"  {name:<12}{a:>12}{b:>15}")
    print()
    out = []

    # the future: hide everything after day t, the answer for day t must not change
    rng = np.random.default_rng(5)
    days = np.sort(rng.choice(np.arange(len(prices) // 5, len(prices) - 1), size=min(args.days, len(prices) // 2), replace=False))
    tested, wrong, t0 = 0, 0, time.time()
    for t in rng.permutation(days):
        tested += 1
        wrong += abs(rule(prices.iloc[: t + 1]).iloc[-1] - p[t]) > 1e-6
        if time.time() - t0 > args.seconds:
            break
    out.append(line("fail" if wrong else "pass", "future",
                    f"on {wrong} of {tested} days the answer changes when tomorrow is hidden. The rule uses prices from the future, so nothing below counts"
                    if wrong else f"with tomorrow hidden it gives the same answer on {tested} of {tested} days"))

    late = sharpe(returns_of(np.r_[0.0, p[:-1]], market, cost), per_year)
    ok = s > 0 and late >= 0.5 * s
    out.append(line("pass" if ok else "warn", "late", f"Sharpe {s:.2f} on time, {late:.2f} if you trade 1 day late"
                    + ("" if ok else ". You will be late some day" if s > 0 else "")))

    if np.ptp(p[1:]) < 1e-9:
        out.append(line("warn", "monkeys", "it holds the same amount every day, so there is no rule to test"))
    else:
        richer, smoother = yearly(r, per_year) > yearly(market, per_year), s > sharpe(market, per_year)
        out.append(line("pass" if smoother else "warn", "holding",
                        "more money than just holding, and a better Sharpe" if richer and smoother else
                        "less money than just holding, but a better Sharpe" if smoother else
                        "more money than just holding, but a worse Sharpe" if richer else
                        "just holding made more money and had a better Sharpe"))
        n = len(p)
        shifts = rng.integers(max(1, n // 50), n - max(1, n // 50), size=MONKEYS)
        beat = np.mean([sharpe(returns_of(np.roll(p, k), market, cost), per_year) < s for k in shifts])
        out.append(line("pass" if beat >= 0.95 else "fail", "monkeys",
                        f"beats {math.floor(beat * 100)}% of {MONKEYS:,} monkeys who buy on random dates" + ("" if beat >= 0.95 else ", needs 95%")))
    if s <= 0:
        out.append(line("fail", "profit", "it loses money after costs"))

    pd.DataFrame({"date": prices.index.strftime("%Y-%m-%d"), "return": np.round(r, 8)})[1:].to_csv(folder / "backtest.csv", index=False)
    print(f"\nwrote {folder.name}/backtest.csv")
    if "fail" in out:
        print("A ✕ means stop. Changing the rule until it passes is how useless rules get through")
    else:
        print(f"Next: python -m alphadesk audit {folder.name}/backtest.csv --tries <how many versions you ran>")
    return out


# ---------------------------------------------------------------- job 5


def load_backtest(folder: Path) -> tuple[np.ndarray, float]:
    b = read_csv(folder / "backtest.csv", ["date", "return"])
    return b["return"].to_numpy(float), days_per_year(b.index)


def check_size(folder: Path, args) -> list[str]:
    if args.limit is None or not 0 < args.limit <= 100:
        raise Problem("say how much you can lose, in percent: python check.py size --limit 15")
    r, per_year = load_backtest(folder)
    half = r - max(r.mean(), 0) / 2
    year = int(round(per_year))
    drops = -worst_drop(paths(half, year))
    bad, usual = float(np.quantile(drops, 0.95)), float(np.median(drops))
    size = min(1.0, args.limit / 100 / bad) if bad > 0 else 1.0
    print("\nif the future is half as good as the backtest, with all your money in:\n")
    print(f"    in a normal year you'd be down {usual:.0%} at some point")
    print(f"    in 1 year out of 20, {bad:.0%} or more\n")
    if size >= 1:
        return [line("pass", "size", f"your limit is {args.limit:g}%, so you can put in all of the money you set aside for this")]
    return [line("pass", "size", f"your limit is {args.limit:g}%, so put in {math.floor(size * 100)}% of the money at most. The rest stays in cash")]


# ---------------------------------------------------------------- jobs 6 and 7


def check_today(folder: Path, args) -> list[str]:
    prices = clean(load_prices(folder))
    last = prices.index[-1]
    if (pd.Timestamp.now().normalize() - last).days > 5:
        raise Problem(f"prices.csv ends on {last:%Y-%m-%d}, update it first")
    now, before = (float(x) for x in load_rule(folder)(prices).iloc[[-1, -2]])
    move = "nothing to do" if abs(now - before) < 1e-6 else "buy" if now > before else "sell"
    print(f"\nafter the close on {last:%Y-%m-%d}, price {prices['close'].iloc[-1]:g}\n")
    return [line("pass", "today", f"the rule wants {now:.0%} of the money in the market, the day before it was {before:.0%}: {move}")]


def check_live(folder: Path, args) -> list[str]:
    prices = clean(load_prices(folder))
    pos = load_rule(folder)(prices)
    orders = read_csv(folder / "orders.csv", ["date", "position", "price"]).sort_index()
    days = orders.index.intersection(prices.index)
    if len(days) < len(orders):
        raise Problem(f"{len(orders) - len(days)} dates in orders.csv aren't in prices.csv, update the prices first")
    print(f"\norders.csv   {len(orders)} days on paper, {days[0]:%Y-%m-%d} to {days[-1]:%Y-%m-%d}\n")
    out = []
    mine, rule = orders["position"].astype(float), pos.reindex(days)
    off = int((np.abs(mine.to_numpy() - rule.to_numpy()) > 1e-6).sum())
    out.append(line("fail" if off else "pass", "same rule", f"on {off} of {len(days)} days you held something the rule didn't ask for"
                    if off else f"all {len(days)} days match strategy.py"))
    change = mine.diff().fillna(mine.iloc[0])
    traded = change[change != 0]
    if len(traded):
        close = prices["close"].reindex(traded.index)
        if "close" in orders:  # a later dividend shifts the old prices in prices.csv, so take the close of that evening
            close = orders["close"].reindex(traded.index).astype(float).fillna(close)
        worse = float((np.sign(traded) * (orders["price"].reindex(traded.index).astype(float) / close - 1)).mean()) * 100
        many = f"{len(traded)} {'trade' if len(traded) == 1 else 'trades'}"
        if math.isnan(worse):
            out.append(line("warn", "price", f"{many} and no price next to them, so this can't be checked"))
        else:
            out.append(line("pass" if worse <= args.cost else "warn", "price",
                            f"{many}, on average {abs(worse):.2f}% {'worse' if worse > 0 else 'better'} than the close. The backtest allowed {args.cost}%"))
    if len(days) >= 20:
        held = mine.reindex(prices.index).ffill().fillna(0.0).to_numpy()
        r = returns_of(held, prices["close"].pct_change().fillna(0.0).to_numpy(), args.cost / 100)
        live = r[prices.index.get_indexer(days)]
        total = float(np.prod(1 + live) - 1)
        past, _ = load_backtest(folder)
        lo, hi = np.quantile(np.prod(1 + paths(past, len(days)), axis=1) - 1, [0.05, 0.95])
        inside = lo <= total <= hi
        out.append(line("pass" if inside else "warn", "result", f"{total:+.1%}. The backtest allows {lo:+.1%} to {hi:+.1%} for {len(days)} days, "
                        + ("so there is nothing to explain" if inside else "so it isn't acting like the thing you tested")))
    else:
        out.append(line("warn", "result", f"{len(days)} days is too short to judge, come back after 20"))
    return out


# ---------------------------------------------------------------- command line


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="The checks for the roadmap", formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["prices", "rule", "size", "today", "live"])
    ap.add_argument("--folder", default=str(Path(__file__).parent / "work"))
    ap.add_argument("--limit", type=float, help="the most you can lose, in percent of the money")
    ap.add_argument("--cost", type=float, default=0.05, help="cost of 1 trade in percent, default 0.05")
    ap.add_argument("--days", type=int, default=200, help="how many days to test with the future hidden")
    ap.add_argument("--seconds", type=float, default=60, help="stop that test after this long")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        out = {"prices": check_prices, "rule": check_rule, "size": check_size, "today": check_today, "live": check_live}[a.what](Path(a.folder), a)
    except Problem as e:
        print(f"\n  ✕ {e}")
        return 1
    print()
    return 1 if "fail" in out else 0


if __name__ == "__main__":
    sys.exit(main())
