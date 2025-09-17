#!/usr/bin/env python3
from pathlib import Path
import pandas as pd
import yfinance as yf
from datetime import date

OUT = Path("data/options")
OUT.mkdir(parents=True, exist_ok=True)

KEEP = ["contractSymbol","lastTradeDate","strike","lastPrice","bid","ask",
        "change","percentChange","volume","openInterest","impliedVolatility","inTheMoney"]

def front_expiry(tkr: yf.Ticker):
    exps = tkr.options
    return exps[0] if exps else None

def window_around_strike(df: pd.DataFrame, center_strike: float, n: int) -> pd.DataFrame:
    df = df.sort_values("strike").reset_index(drop=True)
    if center_strike not in set(df["strike"]):
        center_strike = df.iloc[(df["strike"] - center_strike).abs().argsort()].iloc[0]["strike"]
    pos = df.index[df["strike"] == center_strike][0]
    lo = max(0, pos - n)
    hi = min(len(df), pos + n + 1)
    return df.iloc[lo:hi].copy()

def itm_pm_slices(calls: pd.DataFrame, puts: pd.DataFrame, spot: float, n: int):
    c_itm = calls[calls["strike"] <= spot]
    p_itm = puts[puts["strike"] >= spot]
    c_seed = (c_itm.iloc[(spot - c_itm["strike"]).abs().argsort()].iloc[0]["strike"]
              if not c_itm.empty else calls.iloc[(calls["strike"]-spot).abs().argsort()].iloc[0]["strike"])
    p_seed = (p_itm.iloc[(p_itm["strike"] - spot).abs().argsort()].iloc[0]["strike"]
              if not p_itm.empty else puts.iloc[(puts["strike"]-spot).abs().argsort()].iloc[0]["strike"])
    return window_around_strike(calls, c_seed, n), window_around_strike(puts, p_seed, n)

def fetch_one(ticker: str, n: int = 5):
    tk = yf.Ticker(ticker)
    exp = front_expiry(tk)
    if not exp: return
    spot = float(tk.history(period="1d")["Close"].iloc[-1])
    chain = tk.option_chain(exp)
    calls = chain.calls[[c for c in KEEP if c in chain.calls.columns]].copy()
    puts  = chain.puts [[c for c in KEEP if c in chain.puts.columns]].copy()
    csel, psel = itm_pm_slices(calls, puts, spot, n)
    for df in (csel, psel):
        df.insert(0, "underlying", ticker)
        df.insert(1, "expiry", exp)
        df.insert(2, "spot_ref", spot)
    out = OUT / f"{ticker}_{date.today().isoformat()}_{exp}_ITM_pm{n}.csv"
    pd.concat([csel.assign(type="call"), psel.assign(type="put")]).to_csv(out, index=False)
    print(f"[OK] {ticker} exp={exp} spot={spot:.2f} -> {out}")

def main():
    tickers = ["SPY","IWM","DIA","GLD","AAPL","MSFT","NVDA","AMZN","GOOGL","META","TSLA"]
    for t in tickers:
        try:
            fetch_one(t, n=5)
        except Exception as e:
            print(f"[WARN] {t}: {e}")

if __name__ == "__main__":
    main()
