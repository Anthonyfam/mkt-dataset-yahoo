#!/usr/bin/env python3
from pathlib import Path
import yfinance as yf

OUT = Path("data/underlyings")
OUT.mkdir(parents=True, exist_ok=True)

def ok(msg): print("[OK]", msg)

def dl_daily(tkr: str, start: str, out_name: str):
    df = yf.download(
        tkr,
        start=start,
        interval="1d",        # force daily
        auto_adjust=False,
        progress=False,
    )
    if df.empty:
        print(f"[WARN] no data for {tkr}")
        return
    df = df.dropna(how="all")
    df.index.name = "Date"
    df.to_csv(OUT / out_name)
    ok(f"{tkr} -> {out_name} rows={len(df)} first={df.index.min().date()} last={df.index.max().date()}")

def main():
    # Indices / ETF
    dl_daily("^GSPC","1950-01-01","SPX_index_daily.csv")   # proxy for SPY back to 1950
    dl_daily("^DJI","1950-01-01","DJI_index_daily.csv")    # Dow Jones back to 1950
    dl_daily("^RUT","1984-01-01","RUT_index_daily.csv")    # Russell 2000 since inception
    dl_daily("GLD","2004-01-01","GLD_daily.csv")           # GLD ETF since inception

    # MAG7 from IPO
    for tkr, start in [
        ("AAPL","1980-01-01"),
        ("MSFT","1986-01-01"),
        ("AMZN","1997-01-01"),
        ("NVDA","1999-01-01"),
        ("GOOGL","2004-01-01"),
        ("META","2012-01-01"),
        ("TSLA","2010-01-01"),
    ]:
        dl_daily(tkr, start, f"{tkr}_daily.csv")

if __name__ == "__main__":
    main()
