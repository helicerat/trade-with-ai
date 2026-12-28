"""The whole US stock market, 1 price a day since 1926, with dividends and with the companies that died.

    python example/get_prices.py            writes example/prices.csv

Source: Kenneth R. French data library, free.
https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
"""

import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"


def prices() -> pd.DataFrame:
    raw = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "trade-with-ai"}), timeout=60).read()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    rows = [x.split(",") for x in text.splitlines() if x[:8].isdigit()]
    df = pd.DataFrame([[r[0].strip(), float(r[1]) + float(r[4])] for r in rows], columns=["date", "r"])
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df["close"] = (100 * (1 + df["r"] / 100).cumprod()).round(6)
    return df[["date", "close"]]


if __name__ == "__main__":
    out = Path(__file__).parent / "prices.csv"
    df = prices()
    df.to_csv(out, index=False)
    print(f"{len(df):,} days, {df['date'].iloc[0]} to {df['date'].iloc[-1]}, wrote {out.name}")
